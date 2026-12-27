from unittest.mock import patch

import pytest
from django.db.utils import ConnectionHandler

from django_cloud_sql_connector.connector import close_connectors


@pytest.fixture
def backend():
    return ConnectionHandler(
        {
            "default": {
                "ENGINE": "django_cloud_sql_connector.backends.postgresql",
                "NAME": "inventory",
                "USER": "app",
                "PASSWORD": "test-secret",
                "OPTIONS": {
                    "cloud_sql": {"instance_connection_name": "sample:region:primary"}
                },
                "CONN_MAX_AGE": 60,
                "CONN_HEALTH_CHECKS": True,
            }
        }
    )["default"]


@pytest.fixture
def factory():
    close_connectors()
    with patch("django_cloud_sql_connector.connector.Connector", autospec=True) as mock:
        yield mock
        close_connectors()
