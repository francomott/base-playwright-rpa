"""RPA execution orchestrator."""

from __future__ import annotations

import multiprocessing
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from browser.playwright_factory import PlaywrightFactory
from config.config_loader import ConfigLoader
from core.execution_context import ExecutionContext
from core.execution_result import ExecutionResult
from core.project_paths import ProjectPaths
from core.registry import RpaRegistry
from logs.logger_factory import LoggerFactory
from services.telegram_service import TelegramService


def _run_rpa_in_subprocess(project_root: str, environment: str, rpa_name: str) -> ExecutionResult:
    """Run one RPA in a fresh process."""
    runner = RpaRunner(project_root=Path(project_root), environment=environment)
    return runner.run_rpa(rpa_name)


class RpaRunner:
    """Coordinate isolated RPA executions."""

    def __init__(self, project_root: Path, environment: str | None = None) -> None:
        self.project_paths = ProjectPaths(project_root.resolve())
        self.project_paths.ensure_base_directories()
        self.config_loader = ConfigLoader(self.project_paths)
        self.settings = self.config_loader.load(environment=environment)
        self.logger_factory = LoggerFactory(self.project_paths, self.settings.log_level)
        self.registry = RpaRegistry()

    def run_rpa(self, rpa_name: str) -> ExecutionResult:
        """Run a single RPA flow in the current process."""
        started_at = datetime.now(timezone.utc)
        run_id = self._build_run_id(rpa_name, started_at)
        context = self._build_context(rpa_name, run_id, started_at)
        browser_factory = PlaywrightFactory(self.settings)
        telegram_service = TelegramService(self.settings, context.logger)

        context.logger.info("Execution context created for run_id=%s.", run_id)
        rpa_class = self.registry.get(rpa_name)
        error_message: str | None = None
        success = False

        try:
            with browser_factory.build_session(context) as browser_session:
                rpa = rpa_class(
                    context=context,
                    settings=self.settings,
                    browser_session=browser_session,
                    telegram_service=telegram_service,
                )
                rpa.run()
            success = True
            context.logger.info("RPA completed successfully.")
        except Exception as error:
            error_message = str(error)
            context.logger.exception("RPA failed with an unhandled exception.")
            self._notify_failure(telegram_service, context, error)
        finally:
            finished_at = datetime.now(timezone.utc)
            self.logger_factory.close_logger(context.logger)

        return ExecutionResult(
            run_id=run_id,
            rpa_name=rpa_name,
            environment=self.settings.environment,
            started_at=started_at,
            finished_at=finished_at,
            success=success,
            error_message=error_message,
        )

    def run_many(self, rpa_names: list[str], max_workers: int = 1) -> list[ExecutionResult]:
        """Run multiple RPA flows with process-level isolation."""
        unique_rpa_names = list(dict.fromkeys(rpa_names))
        if max_workers <= 1 or len(unique_rpa_names) <= 1:
            return [self.run_rpa(name) for name in unique_rpa_names]

        worker_count = min(max_workers, len(unique_rpa_names))
        results: list[ExecutionResult] = []
        with ProcessPoolExecutor(
            max_workers=worker_count,
            mp_context=multiprocessing.get_context("spawn"),
        ) as executor:
            futures = {
                executor.submit(
                    _run_rpa_in_subprocess,
                    str(self.project_paths.root),
                    self.settings.environment,
                    rpa_name,
                ): rpa_name
                for rpa_name in unique_rpa_names
            }
            for future in as_completed(futures):
                try:
                    results.append(future.result())
                except Exception as error:
                    failed_rpa_name = futures[future]
                    failed_at = datetime.now(timezone.utc)
                    results.append(
                        ExecutionResult(
                            run_id=f"{failed_rpa_name}_{failed_at.strftime('%Y%m%dT%H%M%S')}_process_error",
                            rpa_name=failed_rpa_name,
                            environment=self.settings.environment,
                            started_at=failed_at,
                            finished_at=failed_at,
                            success=False,
                            error_message=str(error),
                        )
                    )
        return sorted(results, key=lambda item: item.rpa_name)

    def run_all_enabled(self, max_workers: int = 1) -> list[ExecutionResult]:
        """Run all enabled RPA flows from configuration."""
        return self.run_many(self.settings.enabled_rpas, max_workers=max_workers)

    def _build_context(self, rpa_name: str, run_id: str, started_at: datetime) -> ExecutionContext:
        """Create an isolated execution context for one run."""
        log_directory = self.project_paths.build_run_log_directory(rpa_name, started_at)
        screenshot_directory = self.project_paths.build_run_screenshot_directory(rpa_name, started_at, run_id)
        log_directory.mkdir(parents=True, exist_ok=True)
        screenshot_directory.mkdir(parents=True, exist_ok=True)
        logger = self.logger_factory.create_logger(rpa_name=rpa_name, run_id=run_id, log_directory=log_directory)
        return ExecutionContext(
            run_id=run_id,
            rpa_name=rpa_name,
            environment=self.settings.environment,
            started_at=started_at,
            project_paths=self.project_paths,
            settings=self.settings,
            log_directory=log_directory,
            screenshot_directory=screenshot_directory,
            logger=logger,
        )

    def _notify_failure(
        self,
        telegram_service: TelegramService,
        context: ExecutionContext,
        error: Exception,
    ) -> None:
        """Send failure notifications when enabled."""
        message = (
            f"RPA '{context.rpa_name}' failed in environment '{context.environment}'.\n"
            f"Run ID: {context.run_id}\n"
            f"Error: {error}\n"
            f"Traceback:\n{traceback.format_exc(limit=10)}"
        )
        telegram_service.send_message(message)

    @staticmethod
    def _build_run_id(rpa_name: str, started_at: datetime) -> str:
        """Build a stable, traceable run identifier."""
        timestamp = started_at.strftime("%Y%m%dT%H%M%S")
        return f"{rpa_name}_{timestamp}_{uuid4().hex[:8]}"
