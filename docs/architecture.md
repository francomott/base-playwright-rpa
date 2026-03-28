# Architecture

## Principles

- Each flow execution owns its own runtime context.
- Browser resources are created per execution and never shared.
- Logging and artifact output are scoped to the current run.
- Multi-flow execution is designed around process isolation, not threads.

## Extension points

- Add new flow classes under `src/rpas`.
- Put external integrations under `src/services`.
- Add pure shared helpers under `src/utils`.
- Keep []-specific navigation and extraction logic inside concrete RPA classes, not in the runner.
