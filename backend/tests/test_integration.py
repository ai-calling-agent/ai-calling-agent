import os

import pytest
from redis import Redis
from sqlalchemy import inspect, text

from app.db import get_engine


@pytest.mark.skipif(not os.getenv("INTEGRATION_TESTS"), reason="Services not requested")
def test_postgres_migration_and_redis() -> None:
    engine = get_engine()
    try:
        with engine.connect() as connection:
            assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == "589fd11c4a7c"
            assert "agent_profiles" in inspect(connection).get_table_names()
    finally:
        engine.dispose()
    client = Redis.from_url(os.environ["REDIS_URL"])
    try:
        assert client.ping()
    finally:
        client.close()
