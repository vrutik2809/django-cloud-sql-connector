"""Connector settings shared by database backends."""

import re
from dataclasses import dataclass, fields
from typing import Any

from django.core.exceptions import ImproperlyConfigured


@dataclass(frozen=True, slots=True)
class CloudSQLConfig:
    """Validated connector settings, independent of database credentials."""

    instance_connection_name: str
    enable_iam_auth: bool = False
    ip_type: str = "PUBLIC"
    refresh_strategy: str = "LAZY"
    timeout: int = 30
    quota_project: str | None = None

    @classmethod
    def from_settings(cls, settings: dict[str, Any]) -> "CloudSQLConfig":
        values = settings["OPTIONS"].get("cloud_sql")
        if not isinstance(values, dict):
            raise ImproperlyConfigured("Provide OPTIONS['cloud_sql'] as a dictionary.")
        if values.keys() - {field.name for field in fields(cls)}:
            raise ImproperlyConfigured("Unknown cloud_sql option.")
        name = values.get("instance_connection_name")
        if not isinstance(name, str) or not re.fullmatch(
            r"(?:[^:\s/]+:){2,3}[^:\s/]+", name
        ):
            raise ImproperlyConfigured(
                "Expected instance_connection_name as project:region:instance."
            )
        config = cls(**values)
        if not isinstance(config.enable_iam_auth, bool):
            raise ImproperlyConfigured("enable_iam_auth must be a boolean.")
        if config.ip_type not in ("PUBLIC", "PRIVATE", "PSC"):
            raise ImproperlyConfigured("ip_type must be PUBLIC, PRIVATE or PSC.")
        if config.refresh_strategy not in ("LAZY", "BACKGROUND"):
            raise ImproperlyConfigured("refresh_strategy must be LAZY or BACKGROUND.")
        if type(config.timeout) is not int or config.timeout <= 0:
            raise ImproperlyConfigured("timeout must be a positive integer.")
        quota = config.quota_project
        if quota is not None and (not isinstance(quota, str) or not quota.strip()):
            raise ImproperlyConfigured("quota_project must be a nonempty string.")
        if not settings.get("USER"):
            raise ImproperlyConfigured("Cloud SQL requires USER.")
        if config.enable_iam_auth and settings.get("PASSWORD"):
            raise ImproperlyConfigured(
                "Omit PASSWORD for automatic IAM authentication."
            )
        if not config.enable_iam_auth and not settings.get("PASSWORD"):
            raise ImproperlyConfigured("Provide PASSWORD or enable IAM authentication.")
        return config
