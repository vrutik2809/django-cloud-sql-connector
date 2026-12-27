# Contributing

Read [AGENTS.md](AGENTS.md) and [the testing guide](docs/testing.md). Start with
Python 3.12, create a virtual environment with `uv venv --python 3.12` and run
`uv sync --extra postgresql --dev`. Add a regression test for each fix.
Use `uv run --extra postgresql ruff format .` before running the validation commands.

Keep driver code in its backend. Include the Django and Python versions in bug
reports and remove credentials and instance identifiers. Use Conventional
Commits such as `fix: preserve PostgreSQL isolation level`. Update the changelog
and affected examples. Follow [the release checklist](docs/releasing.md).
