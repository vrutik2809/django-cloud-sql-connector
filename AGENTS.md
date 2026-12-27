# Working on django-cloud-sql-connector

This beta package connects Django to Cloud SQL via Google's Python Connector.
PostgreSQL is the first backend. Keep the connector lifecycle and configuration
independent of driver details so MySQL can follow later.

## Development

- Create the environment first with `uv venv --python 3.12`, then run
  `uv sync --extra postgresql --dev`. Use uv for dependencies and commands.
  Commit uv.lock with dependency changes. Keep drivers in optional extras.
- Support Python 3.12+ and Django 5.0+ on compatible combinations. Use modern
  type annotations, PEP 8, descriptive names, Ruff (88 columns) and mypy.
- Extend Django's native backend. Preserve its transactions, adapters, health
  checks and connection ownership. Never patch global drivers. Document public
  interfaces and non-obvious behavior. Keep changes focused.
- Keep connector settings under DATABASES → OPTIONS → cloud_sql. See
  docs/configuration.md for the public contract. Use ADC and delegate certificate
  and IAM refresh to Google. Initialize lazily and isolate worker processes.
  Protect shared state across threads. Never log credentials or tokens.
- Never commit keys, credentials or local environment files. Live tests require
  explicit opt-in and a disposable database. Default tests must run offline.

## Validation and releases

Add tests for new behavior and regressions. Run these checks before handoff.

```sh
uv run --extra postgresql ruff check .
uv run --extra postgresql ruff format --check .
uv run --extra postgresql mypy src
uv run --extra postgresql pytest
uv build
```

Maintain at least 90% unit coverage. Update docs and CHANGELOG.md for user-facing
changes, including breaking changes. Use Conventional Commits and preserve user
edits. Keep PEP 440 beta versions and the Beta classifier until real Cloud SQL
validation is recorded per docs/releasing.md. Obtain explicit approval for
stable promotion, publishing, pushing or creating releases.
