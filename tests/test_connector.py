from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from unittest.mock import Mock, patch

import pytest
from google.auth.credentials import AnonymousCredentials

from django_cloud_sql_connector.conf import CloudSQLConfig
from django_cloud_sql_connector.connector import (
    _after_fork,
    close_connectors,
    get_connector,
)

CONFIG = CloudSQLConfig("sample:region:primary")


@pytest.mark.parametrize("ip", ["PUBLIC", "PRIVATE", "PSC"])
def test_real_connector_constructor_offline(ip):
    with patch("google.auth.default", return_value=(AnonymousCredentials(), None)):
        try:
            config = replace(CONFIG, ip_type=ip, enable_iam_auth=True)
            connector = get_connector(config)
            # Exercise the real sync bridge before closing the worker loop.
            with patch.object(connector, "connect_async") as handshake:
                connection = connector.connect(
                    config.instance_connection_name, "psycopg"
                )
                assert connection is handshake.return_value
        finally:
            close_connectors()


def test_concurrent_reuse_and_cleanup(factory):
    with ThreadPoolExecutor(max_workers=8) as workers:
        results = list(workers.map(get_connector, [CONFIG] * 32))
    assert all(item is factory.return_value for item in results)
    factory.assert_called_once()
    close_connectors()
    close_connectors()
    factory.return_value.close.assert_called_once()


def test_instances_and_child_workers(factory):
    first, second, child = Mock(), Mock(), Mock()
    factory.side_effect = [first, second, child]
    assert get_connector(CONFIG) is first
    assert (
        get_connector(
            replace(CONFIG, instance_connection_name="sample:region:secondary")
        )
        is second
    )
    _after_fork()
    assert get_connector(CONFIG) is child
    close_connectors()
    child.close.assert_called_once()
    first.close.assert_not_called()
    second.close.assert_not_called()


def test_retry_after_initialization_failure(factory):
    factory.side_effect = [TimeoutError(), Mock()]
    with pytest.raises(TimeoutError):
        get_connector(CONFIG)
    get_connector(CONFIG)
    assert factory.call_count == 2
