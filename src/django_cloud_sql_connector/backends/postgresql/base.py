"""Use Django's PostgreSQL backend with a local Psycopg adapter."""

from typing import Any

import psycopg
from django.core.exceptions import ImproperlyConfigured
from django.db.backends.postgresql.base import DatabaseWrapper as PostgreSQLWrapper

from ...conf import CloudSQLConfig
from ...connector import get_connector
from .client import DatabaseClient


class _CloudSQLDriver:
    """Delegate exception types and native driver APIs to Psycopg."""

    def __getattr__(self, name: str) -> Any:
        return getattr(psycopg, name)

    def connect(
        self, *, cloud_sql: CloudSQLConfig, dbname: str, **params: Any
    ) -> psycopg.Connection:
        try:
            return get_connector(cloud_sql).connect(
                cloud_sql.instance_connection_name, "psycopg", db=dbname, **params
            )
        except psycopg.Error:
            raise
        except Exception as exc:
            # Django wraps DB-API errors. Keep the provider failure for debugging.
            raise psycopg.OperationalError("Cloud SQL connection failed.") from exc


_RESERVED = {
    "host",
    "hostaddr",
    "port",
    "service",
    "servicefile",
    "conninfo",
    "db",
    "dbname",
    "database",
    "user",
    "password",
    "passfile",
    "pool",
    "connect_timeout",
    "timeout",
    "ip_type",
    "enable_iam_auth",
    "driver",
    "instance_connection_string",
    "gssencmode",
    "requiressl",
}


class DatabaseWrapper(PostgreSQLWrapper):
    """Django PostgreSQL engine using the Google Cloud SQL Python Connector."""

    Database: Any = _CloudSQLDriver()
    client_class = DatabaseClient

    def get_connection_params(self) -> dict[str, Any]:
        settings = self.settings_dict
        options = settings["OPTIONS"]
        if settings.get("HOST") or settings.get("PORT"):
            raise ImproperlyConfigured("Remove HOST and PORT when using Cloud SQL.")
        if not isinstance(options, dict):
            raise ImproperlyConfigured("OPTIONS must be a dictionary.")
        if _RESERVED.intersection(options) or any(
            not isinstance(k, str) or k.startswith("ssl") for k in options
        ):
            raise ImproperlyConfigured(
                "Remove conflicting connection, authentication, SSL or pool options. "
                "Use OPTIONS['cloud_sql'] for connector settings."
            )
        config = CloudSQLConfig.from_settings(settings)
        params = super().get_connection_params()
        params["cloud_sql"] = config
        return params
