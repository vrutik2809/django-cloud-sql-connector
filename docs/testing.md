# Testing

Run `uv sync --extra postgresql --dev` then
`uv run --extra postgresql pytest` for the default offline suite.
It mocks ADC and the network handshake and enforces 90% line coverage.
Use `uv run --extra postgresql --with "Django==5.0.0" python -m pytest`
to check the minimum version on Python 3.12.

## Live Cloud SQL validation

Use a dedicated disposable PostgreSQL instance. The runner creates, migrates
and drops a randomly named test database. The login needs CREATEDB and
access to the postgres maintenance database. Do not use production credentials.
Set up [ADC and database roles](authentication.md) first.

Set these environment variables in a separate shell.

| Variable | Value |
| --- | --- |
| CLOUD_SQL_LIVE | 1 |
| INSTANCE_CONNECTION_NAME | project:region:instance |
| DB_NAME | Existing database on the test instance |
| DB_USER | Built-in or IAM database username |
| DB_AUTH | password or iam |
| DB_PASSWORD | Secret for password mode only |
| DB_IP_TYPE | PUBLIC (default), PRIVATE or PSC |
| CLOUD_SQL_SOAK | Optional 1 to include the 65-minute refresh check |

Run `uv run --extra postgresql pytest -m live --no-cov` for each login
mode. The live suite verifies migrations, CRUD, commits, rollback, concurrent
sessions and reconnects. The soak test repeats a query and opens a new
session after the refresh interval. Check that the test database was removed
after any interrupted run. Unset CLOUD_SQL_LIVE when finished.

For staging load tests run concurrent requests through multiple worker
processes. Record latency, connection counts, errors, memory and thread
counts before and after recycling workers. Verify recovery after a controlled
disconnect. Save sanitized results alongside the release checklist.
