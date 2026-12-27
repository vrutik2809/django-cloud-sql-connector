import pytest
from django.core.exceptions import ImproperlyConfigured


@pytest.mark.parametrize(
    "key,value",
    [
        ("instance_connection_name", "invalid"),
        ("instance_connection_name", None),
        ("ip_type", "AUTO"),
        ("timeout", 0),
        ("timeout", True),
        ("timeout", 1.5),
        ("quota_project", ""),
        ("enable_iam_auth", "false"),
        ("enable_iam_auth", True),
        ("refresh_strategy", "never"),
        ("unknown", "test-secret"),
    ],
)
def test_invalid_settings(backend, key, value, factory):
    backend.settings_dict["OPTIONS"]["cloud_sql"][key] = value
    with pytest.raises(ImproperlyConfigured) as error:
        backend.get_connection_params()
    assert "test-secret" not in str(error.value)
    factory.assert_not_called()


@pytest.mark.parametrize(
    "key,value",
    [
        ("HOST", "127.0.0.1"),
        ("PORT", "5432"),
        ("USER", ""),
        ("PASSWORD", ""),
        ("OPTIONS", {}),
        ("OPTIONS", None),
        ("NAME", ""),
    ],
)
def test_missing_or_conflicting_values(backend, key, value):
    backend.settings_dict[key] = value
    with pytest.raises(ImproperlyConfigured):
        backend.get_connection_params()


@pytest.mark.parametrize(
    "key",
    [
        "host",
        "hostaddr",
        "sslmode",
        "sslrootcert",
        "pool",
        "service",
        "password",
        "dbname",
        "conninfo",
        "timeout",
    ],
)
def test_reserved_options(backend, key):
    backend.settings_dict["OPTIONS"][key] = True
    with pytest.raises(ImproperlyConfigured):
        backend.get_connection_params()
