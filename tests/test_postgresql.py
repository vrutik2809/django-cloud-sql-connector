import psycopg
import pytest
from django.core.management.base import CommandError
from django.db import OperationalError
from django.db.backends.postgresql.base import DatabaseWrapper


def connect(backend):
    return backend.get_new_connection(backend.get_connection_params())


def test_password_and_native_options(backend, factory):
    backend.settings_dict["OPTIONS"].update(
        application_name="inventory",
        isolation_level=psycopg.IsolationLevel.SERIALIZABLE,
    )
    params = backend.get_connection_params()
    factory.assert_not_called()
    session = backend.get_new_connection(params)
    factory.assert_called_once_with(
        ip_type="PUBLIC",
        enable_iam_auth=False,
        refresh_strategy="LAZY",
        timeout=30,
        quota_project=None,
    )
    call = factory.return_value.connect.call_args
    assert call.args == ("sample:region:primary", "psycopg")
    assert call.kwargs == {
        **{k: v for k, v in params.items() if k not in ("dbname", "cloud_sql")},
        "db": "inventory",
    }
    assert call.kwargs["password"] == "test-secret"
    assert call.kwargs["user"] == "app"
    assert call.kwargs["application_name"] == "inventory"
    assert call.kwargs["cursor_factory"] and call.kwargs["context"]
    assert session.isolation_level == psycopg.IsolationLevel.SERIALIZABLE
    assert DatabaseWrapper.Database is psycopg


@pytest.mark.parametrize("ip", ["PRIVATE", "PSC", "PUBLIC"])
def test_iam(backend, factory, ip):
    backend.settings_dict["PASSWORD"] = ""
    options = backend.settings_dict["OPTIONS"]["cloud_sql"]
    options.update(
        ip_type=ip,
        enable_iam_auth=True,
        timeout=10,
        quota_project="billing",
        refresh_strategy="BACKGROUND",
    )
    connect(backend)
    factory.assert_called_once_with(
        ip_type=ip,
        enable_iam_auth=True,
        timeout=10,
        quota_project="billing",
        refresh_strategy="BACKGROUND",
    )
    assert "password" not in factory.return_value.connect.call_args.kwargs
    assert isinstance(options, dict)


def test_maintenance_database(backend, factory):
    backend.settings_dict["NAME"] = None
    connect(backend)
    assert factory.return_value.connect.call_args.kwargs["db"] == "postgres"


def test_aliases_share_connector_but_keep_database_and_user(backend, factory):
    other = backend.copy(alias="reporting")
    other.settings_dict.update(NAME="reports", USER="reader")
    connect(backend)
    connect(other)
    factory.assert_called_once()
    assert [
        (c.kwargs["db"], c.kwargs["user"])
        for c in factory.return_value.connect.call_args_list
    ] == [("inventory", "app"), ("reports", "reader")]


def test_reuse_and_health_check(backend, factory):
    backend.connection = connect(backend)
    assert backend.is_usable()
    backend.connection.cursor.side_effect = psycopg.OperationalError()
    assert not backend.is_usable()
    backend.close()
    connect(backend)
    factory.assert_called_once()
    assert factory.return_value.connect.call_count == 2
    factory.return_value.close.assert_not_called()


@pytest.mark.parametrize(
    "failure", [TimeoutError("test-secret"), psycopg.OperationalError("unavailable")]
)
def test_django_error_mapping(backend, factory, failure):
    factory.return_value.connect.side_effect = failure
    with pytest.raises(OperationalError) as error, backend.wrap_database_errors:
        connect(backend)
    assert "test-secret" not in str(error.value)


def test_dbshell(backend):
    with pytest.raises(CommandError, match="psql"):
        backend.client.runshell([])
