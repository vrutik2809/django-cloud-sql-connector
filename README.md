# Django Cloud SQL Connector

**Beta · 0.1.0b1** — Live Cloud SQL validation is pending. Use a test
environment before adopting this backend for production.

Connect Django to Cloud SQL for PostgreSQL without a proxy sidecar. Django
manages PostgreSQL sessions and transactions. The [Google Python Connector](https://github.com/GoogleCloudPlatform/cloud-sql-python-connector)
handles authorization, encryption and certificate refresh. Its Psycopg 3
adapter forwards traffic inside the application process.

## Quick start

Use Python 3.12+ and a compatible Django 5.0+ release. From this checkout
install the PostgreSQL extra and configure [Google credentials](docs/authentication.md).

```sh
uv venv --python 3.12
uv sync --extra postgresql
gcloud auth application-default login
```

For another Django project, run `uv add "/path/to/django-cloud-sql-connector[postgresql]"`
from that project. Set these values in its Django settings.

```python
import os

DATABASES = {
    "default": {
        "ENGINE": "django_cloud_sql_connector.backends.postgresql",
        "NAME": os.environ["DB_NAME"],
        "USER": os.environ["DB_USER"],
        "PASSWORD": os.environ["DB_PASSWORD"],
        "OPTIONS": {
            "cloud_sql": {
                "instance_connection_name": os.environ["INSTANCE_CONNECTION_NAME"],
                "ip_type": "PRIVATE",
            },
        },
        "CONN_HEALTH_CHECKS": True,
    },
}
```

Use a connection name such as `my-project:us-central1:inventory`. Private IP
requires a network path to the instance. For public IP set `ip_type` to `PUBLIC`.
For automatic IAM login, omit the PASSWORD line above and set
`"enable_iam_auth": True` inside `cloud_sql`. Use the database username for
the ADC identity. No INSTALLED_APPS entry is needed.

Verify connectivity from the application directory.

```sh
uv run python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print(connection.is_usable())"
uv run python manage.py migrate --plan
```

## Moving off a sidecar

Give the application identity Cloud SQL access and verify network reachability.
Change ENGINE, remove HOST, PORT and proxy-specific options, and add cloud_sql.
Test a staging worker with the proxy disabled. Check reads, writes and reconnects
before removing the sidecar. Keep the previous deployment available for rollback.
Models and migration files need no changes.

## Guides

- [Installation](docs/installation.md) and [settings](docs/configuration.md)
- [Password and IAM login](docs/authentication.md)
- [Deployment](docs/deployment.md) and [troubleshooting](docs/troubleshooting.md)
- [Testing](docs/testing.md), [contributing](CONTRIBUTING.md) and [beta releases](docs/releasing.md)

PostgreSQL is the only engine in this beta. Django's optional Psycopg pool
and `dbshell` are unsupported.
