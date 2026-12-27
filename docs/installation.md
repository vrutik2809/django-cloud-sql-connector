# Installing the connector

Use Python 3.12 or newer with a compatible Django version. The minimum pair
is Python 3.12 and Django 5.0. Choose a maintained Django release for deployment.
The PostgreSQL extra installs Psycopg 3 with binary dependencies. This package
provides a Django ENGINE and requires no application registration.

From a local checkout, build the wheel with `uv build`. From your application's
directory, replace the path below with that wheel's location.

```sh
uv add "/path/to/dist/django_cloud_sql_connector-<version>-py3-none-any.whl[postgresql]"
```

For a published version, use
`uv add "django-cloud-sql-connector[postgresql]"`.
Configure [authentication](authentication.md) and follow the
[quick start](../README.md#quick-start). Each Django database alias can
select its own engine and Cloud SQL configuration.
