# RPA

Base infrastructure for isolated RPA automation flows built with Python and Playwright.

## Setup

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
```

## Run

Run one flow:

```bash
python main.py --environment local --rpa rpa_sample
```

Run all enabled flows:

```bash
python main.py --environment local --all
```

Run multiple named flows:

```bash
python main.py --environment local --rpas rpa_sample another_flow
```

## Notes

- Scheduling is intentionally external to the project.
- Each flow execution creates its own context, logger, browser session, and artifact directories.
- Business logic should be added inside concrete classes under `src/rpas`.
