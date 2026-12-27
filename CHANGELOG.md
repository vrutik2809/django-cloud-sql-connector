# Changelog

## 0.1.0b1 (unreleased)

- Added beta publishing to PyPI after a pull request merges into main and CI passes.
- Attach the verified wheel and source archive to a GitHub prerelease after PyPI publication.

- Added a Django PostgreSQL backend for Cloud SQL using Psycopg 3.
- Added password and automatic IAM login, public and private IP, PSC,
  lazy and background refresh, and process-local connector reuse.
- Live Cloud SQL validation is pending. Pooling and dbshell are unsupported.
