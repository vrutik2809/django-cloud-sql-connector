# Initial development

- Added a Django PostgreSQL backend for Cloud SQL using Psycopg 3.
- Added password and automatic IAM login, public and private IP, PSC,
  lazy and background refresh, and process-local connector reuse.
- Automated releases from reviewed pull requests on `main`.
- Live Cloud SQL validation is pending. Pooling and dbshell are unsupported.
