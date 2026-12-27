# Changelog

## 0.1.0 (2026-12-27)


### Features

* add Django PostgreSQL backend for Google Cloud SQL ([5daa478](https://github.com/vrutik2809/django-cloud-sql-connector/commit/5daa478303b055dce4eb7dd2eb2baa1173d7a06a))

## Initial development

- Added a Django PostgreSQL backend for Cloud SQL using Psycopg 3.
- Added password and automatic IAM login, public and private IP, PSC,
  lazy and background refresh, and process-local connector reuse.
- Automated releases from reviewed pull requests on `main`.
- Live Cloud SQL validation is pending. Pooling and dbshell are unsupported.
