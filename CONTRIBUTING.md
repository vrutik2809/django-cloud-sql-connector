# Contributing

Read [AGENTS.md](AGENTS.md) and [the testing guide](docs/testing.md). Start with
Python 3.12, create a virtual environment with `uv venv --python 3.12` and run
`uv sync --extra postgresql --dev`. Add a regression test for each fix.
Use `uv run --extra postgresql ruff format .` before running the validation commands.

Keep driver code in its backend. Include the Django and Python versions in bug
reports and remove credentials and instance identifiers. Update affected
examples and document migration steps for breaking changes.

Work on a short-lived branch from `main`. Use a Conventional Commit PR title
such as `fix: preserve PostgreSQL isolation level` or
`feat(postgresql)!: change connection defaults`. Squash merge using this title.
Release Please reads the resulting commit to update versions and the changelog.
See [the release guide](docs/releasing.md) for versioning and release approval.
