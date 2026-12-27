from collections.abc import Iterable

from django.core.management.base import CommandError
from django.db.backends.postgresql.client import DatabaseClient as PostgreSQLClient


class DatabaseClient(PostgreSQLClient):
    def runshell(self, parameters: Iterable[str]) -> None:
        raise CommandError(
            "dbshell cannot use the in-process connector. Use psql with a separate Cloud SQL Auth Proxy."
        )
