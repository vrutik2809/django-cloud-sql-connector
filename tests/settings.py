import os
from uuid import uuid4

SECRET_KEY = "test-only"
USE_TZ = True
INSTALLED_APPS = ["django.contrib.contenttypes"]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}

if os.getenv("CLOUD_SQL_LIVE") == "1":
    iam = os.environ["DB_AUTH"] == "iam"
    if os.environ["DB_AUTH"] not in ("password", "iam"):
        raise ValueError("Set DB_AUTH to iam or password.")
    DATABASES["default"] = {
        "ENGINE": "django_cloud_sql_connector.backends.postgresql",
        "NAME": os.environ["DB_NAME"],
        "TEST": {"NAME": f"test_connector_{uuid4().hex}"},
        "USER": os.environ["DB_USER"],
        "PASSWORD": "" if iam else os.environ["DB_PASSWORD"],
        "OPTIONS": {
            "cloud_sql": {
                "instance_connection_name": os.environ["INSTANCE_CONNECTION_NAME"],
                "enable_iam_auth": iam,
                "ip_type": os.getenv("DB_IP_TYPE", "PUBLIC"),
            }
        },
        "CONN_HEALTH_CHECKS": True,
    }
