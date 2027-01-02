import os

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.db import get_engine


@pytest.mark.skipif(not os.getenv("INTEGRATION_TESTS"), reason="Services not requested")
def test_schema_constraints_and_numberless_session() -> None:
    engine = get_engine()
    try:
        with engine.connect() as connection:
            transaction = connection.begin()

            def insert(sql: str) -> int:
                return int(connection.execute(text(sql)).scalar_one())

            def rejected(sql: str) -> None:
                with pytest.raises(DBAPIError), connection.begin_nested():
                    connection.execute(text(sql))

            team = insert("INSERT INTO teams (name) VALUES ('DEMO team') RETURNING id")
            other_team = insert("INSERT INTO teams (name) VALUES ('DEMO other') RETURNING id")
            user = insert(
                "INSERT INTO users (role, team_id) "
                f"VALUES ('admin', {team}) RETURNING id"
            )
            profile = insert("INSERT INTO agent_profiles (name) VALUES ('DEMO') RETURNING id")
            version = insert(
                "INSERT INTO agent_versions (agent_id, version, config) "
                f"VALUES ({profile}, 1, '{{}}') RETURNING id"
            )
            session = insert(
                "INSERT INTO manual_test_sessions "
                "(user_id, agent_version_id, provider, model, voice, status) "
                f"VALUES ({user}, {version}, 'demo', 'demo', 'demo', 'ended') RETURNING id"
            )
            connection.execute(
                text(
                    "INSERT INTO conversation_events (test_session_id, event_type) "
                    f"VALUES ({session}, 'demo')"
                )
            )
            rejected(f"UPDATE agent_versions SET version = 2 WHERE id = {version}")
            rejected(f"DELETE FROM agent_versions WHERE id = {version}")
            rejected("INSERT INTO conversation_events (event_type) VALUES ('orphan')")
            rejected(
                "INSERT INTO lead_imports "
                "(team_id, uploader_id, idempotency_key, filename, row_count, accepted_count, rejected_count) "
                "VALUES (99999999, 99999999, 'orphan', 'demo', 1, 1, 0)"
            )
            import_sql = (
                "INSERT INTO lead_imports "
                "(team_id, uploader_id, idempotency_key, filename, row_count, accepted_count, rejected_count) "
                f"VALUES ({team}, {user}, 'demo-key', 'demo.csv', 1, 1, 0)"
            )
            import_id = insert(import_sql + " RETURNING id")
            rejected(import_sql)
            lead = insert(
                "INSERT INTO leads (team_id, import_id, phone_e164) "
                f"VALUES ({team}, {import_id}, '+12025550100') RETURNING id"
            )
            rejected(
                "INSERT INTO leads (team_id, import_id, phone_e164) "
                f"VALUES ({other_team}, {import_id}, '+12025550101')"
            )
            campaign = insert(
                "INSERT INTO campaigns "
                "(team_id, agent_version_id, name, objective, timezone, max_attempts, concurrency) "
                f"VALUES ({team}, {version}, 'demo', 'demo', 'UTC', 1, 1) RETURNING id"
            )
            job_sql = (
                "INSERT INTO call_jobs (team_id, campaign_id, lead_id, idempotency_key) "
                f"VALUES ({team}, {campaign}, {lead}, 'job-key')"
            )
            job = insert(job_sql + " RETURNING id")
            rejected(
                "INSERT INTO call_jobs (team_id, campaign_id, lead_id, idempotency_key) "
                f"VALUES ({other_team}, {campaign}, {lead}, 'cross-team')"
            )
            rejected(job_sql)
            rejected(
                "INSERT INTO call_jobs (team_id, campaign_id, lead_id, idempotency_key) "
                f"VALUES ({team}, {campaign}, {lead}, 'another-key')"
            )
            attempt_sql = (
                "INSERT INTO call_attempts (job_id, attempt_number, idempotency_key) "
                f"VALUES ({job}, 1, 'attempt-key')"
            )
            attempt = insert(attempt_sql + " RETURNING id")
            rejected(attempt_sql)
            rejected(
                "INSERT INTO calls (attempt_id, mode, status, outcome) "
                f"VALUES ({attempt}, 'simulation', 'completed', 'invented')"
            )
            connection.execute(
                text(
                    "INSERT INTO calls (attempt_id, mode, status, outcome) "
                    f"VALUES ({attempt}, 'simulation', 'completed', 'interested')"
                )
            )
            transaction.rollback()
    finally:
        engine.dispose()
