"""Process-local Cloud SQL connector lifecycle."""

import atexit
import os
from contextlib import ExitStack
from threading import Lock

from google.cloud.sql.connector import Connector

from .conf import CloudSQLConfig

_lock = Lock()
_connectors: dict[CloudSQLConfig, Connector] = {}


def _after_fork() -> None:
    # Background threads and locks from the parent cannot run in the child.
    global _lock, _connectors
    _lock = Lock()
    _connectors = {}


if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=_after_fork)


def get_connector(config: CloudSQLConfig) -> Connector:
    """Reuse the connector across threads, leaving DB sessions to Django."""
    with _lock:
        if config not in _connectors:
            _connectors[config] = Connector(
                ip_type=config.ip_type,
                enable_iam_auth=config.enable_iam_auth,
                refresh_strategy=config.refresh_strategy,
                timeout=config.timeout,
                quota_project=config.quota_project,
            )
        return _connectors[config]


@atexit.register
def close_connectors() -> None:
    """Release all connectors after the worker has stopped serving traffic."""
    with ExitStack() as stack, _lock:
        for connector in _connectors.values():
            stack.callback(connector.close)
        _connectors.clear()
