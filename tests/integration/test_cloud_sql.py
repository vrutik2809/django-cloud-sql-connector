"""Run only on a dedicated Cloud SQL test instance."""

import os
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from django.contrib.contenttypes.models import ContentType
from django.db import connection, transaction
from django.db.migrations.recorder import MigrationRecorder

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.getenv("CLOUD_SQL_LIVE") != "1", reason="requires Cloud SQL"),
    pytest.mark.django_db(transaction=True),
]


def test_migrations_crud_transactions():
    assert ("contenttypes", "0001_initial") in MigrationRecorder(
        connection
    ).applied_migrations()
    with transaction.atomic():
        item = ContentType.objects.create(app_label="probe", model="original")
    with transaction.atomic():
        ContentType.objects.filter(pk=item.pk).update(model="changed")
        item.refresh_from_db()
        assert item.model == "changed"
        transaction.set_rollback(True)
    item.refresh_from_db()
    assert item.model == "original"
    item.delete()
    assert not ContentType.objects.filter(app_label="probe").exists()


def query():
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)


def worker():
    try:
        query()
    finally:
        connection.close()


def test_concurrent_connections_and_recovery():
    query()
    connection.connection.close()
    connection.close_if_unusable_or_obsolete()
    query()
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda _: worker(), range(8)))


@pytest.mark.skipif(os.getenv("CLOUD_SQL_SOAK") != "1", reason="one-hour refresh test")
def test_refresh():
    query()
    time.sleep(3900)
    query()
    connection.close()
    query()
