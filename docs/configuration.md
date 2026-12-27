# Database settings

Set ENGINE to `django_cloud_sql_connector.backends.postgresql`.
NAME is the PostgreSQL database, USER is its login and PASSWORD is required
for built-in authentication. Omit PASSWORD for IAM. Leave HOST and PORT empty.

Place these keys inside `DATABASES[alias]["OPTIONS"]["cloud_sql"]`.

| Key | Default | Meaning |
| --- | --- | --- |
| instance_connection_name | Required | Cloud SQL connection name, typically project:region:instance |
| enable_iam_auth | False | Boolean for automatic IAM database login |
| ip_type | PUBLIC | PUBLIC, PRIVATE or PSC |
| refresh_strategy | LAZY | LAZY refreshes on demand, BACKGROUND schedules refreshes |
| timeout | 30 | Positive integer connection timeout in seconds, separate from statement timeout |
| quota_project | None | Google API quota project override |

Use uppercase string values. Unknown connector keys raise ImproperlyConfigured.
Keep Django and Psycopg settings such as `isolation_level`, `assume_role`,
`application_name` and `prepare_threshold` beside cloud_sql in OPTIONS.
The connector controls routing, TLS and connection timeout. Remove libpq
service, host, SSL, connect_timeout and pool options and any conflicting
environment variables such as PGHOSTADDR or PGSERVICE.

Django owns each database connection. CONN_MAX_AGE and CONN_HEALTH_CHECKS
work at the database alias level. Matching connector configurations in a worker
share refresh resources even when database names and login users differ.
The package never shares a Django session between threads.
