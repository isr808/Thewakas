# AGENTS.md

## Cursor Cloud specific instructions

Play-Protect is a single Python package (`src/play_protect/`) — a pediatric chronic-care AI companion. It is a library + CLI demo with no web server, database, or external services. Standard commands live in `pyproject.toml` and `README.md`; this section only captures non-obvious caveats.

### Environment
- Python 3.11+ (VM has 3.12). Dependencies are installed into a project-local virtualenv at `.venv/` via `pip install -e ".[dev]"` (the startup update script handles this). Activate with `source .venv/bin/activate`, or call tools directly as `.venv/bin/<tool>`.
- The editable install (`-e`) is what makes the `play_protect` package importable (its code lives under `src/`). If you run tools without installing, set `PYTHONPATH=src`.
- Creating the venv requires the system package `python3.12-venv` (already present in the environment snapshot; not part of the update script).

### Run
- Demo scenarios (non-interactive, best for verification): `.venv/bin/python -m play_protect.demo --scenarios`
- Interactive companion chat: `.venv/bin/python -m play_protect.demo` (or the console script `.venv/bin/play-protect-demo`). Interactive mode reads from stdin; pipe input for scripted runs, e.g. `printf 'Hi\nglucose 55\nquit\n' | .venv/bin/play-protect-demo`.
- Note: the `play-protect` console script declared in `pyproject.toml` points at `play_protect.cli:main`, but `cli.py` does not exist yet — only `play-protect-demo` / `python -m play_protect.demo` work.

### Test / lint / build
- Tests: `.venv/bin/python -m pytest` (config in `[tool.pytest.ini_options]`). As of environment setup, 33 pass and 3 fail; the 3 failures are pre-existing assertion/wording mismatches in the test suite (medical alerter recommended-action text and one companion escalation flag), not environment problems.
- Lint: `.venv/bin/ruff check src/play_protect src/tests`; format check: `.venv/bin/black --check src/play_protect src/tests`. Both currently report many pre-existing style findings; the tooling itself works.
- Build: `.venv/bin/python -m build` (hatchling) produces a wheel + sdist in `dist/`.

### Repo layout note
- The actual codebase currently lives on the feature branch `cursor/play-protect-core-concept-5aec` (draft PR #1). The `main` branch is only a stub README, so setup/dev commands that reference `pyproject.toml` only work on branches that contain the code.
