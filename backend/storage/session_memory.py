
import sqlite3
import json
import uuid

from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "session_memory.db"


# Fields that can be updated during an agent session.
JSON_FIELDS = {
    "current_metrics",
    "identified_problems",
    "candidate_optimizations",
    "agent_notes"
}


def initialize_session_database():
    """
    Create the agent session memory database.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS agent_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                session_id TEXT UNIQUE,
                notebook_name TEXT,

                created_at TEXT,
                updated_at TEXT,

                current_execution_id TEXT,

                current_metrics TEXT,
                identified_problems TEXT,
                candidate_optimizations TEXT,

                approval_status TEXT,
                agent_notes TEXT,

                status TEXT
            )
        """)

        connection.commit()


def create_session(notebook_name="Untitled Notebook"):
    """
    Create a new agent optimization session.
    """

    session_id = uuid.uuid4().hex
    timestamp = datetime.now(timezone.utc).isoformat()

    initial_state = {
        "current_execution_id": None,
        "current_metrics": {},
        "identified_problems": [],
        "candidate_optimizations": [],
        "approval_status": "not_required",
        "agent_notes": [],
        "status": "active"
    }

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            INSERT INTO agent_sessions (
                session_id,
                notebook_name,
                created_at,
                updated_at,
                current_execution_id,
                current_metrics,
                identified_problems,
                candidate_optimizations,
                approval_status,
                agent_notes,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            notebook_name,
            timestamp,
            timestamp,
            None,
            json.dumps({}),
            json.dumps([]),
            json.dumps([]),
            "not_required",
            json.dumps([]),
            "active"
        ))

    return get_session(session_id)


def get_session(session_id):
    """
    Retrieve a session and restore its JSON fields.
    """

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT *
            FROM agent_sessions
            WHERE session_id = ?
        """, (session_id,))

        record = cursor.fetchone()

    if record is None:
        return None

    result = dict(record)

    for field in JSON_FIELDS:
        result[field] = json.loads(result[field] or "[]")

    return result


def update_session(session_id, **updates):
    """
    Update selected fields in the current session.
    """

    allowed_fields = {
        "current_execution_id",
        "current_metrics",
        "identified_problems",
        "candidate_optimizations",
        "approval_status",
        "agent_notes",
        "status"
    }

    if not updates:
        return get_session(session_id)

    invalid_fields = set(updates) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Unsupported session fields: {invalid_fields}"
        )

    update_values = {}

    for field, value in updates.items():
        if field in JSON_FIELDS:
            value = json.dumps(value)

        update_values[field] = value

    update_values["updated_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    assignments = ", ".join(
        f"{field} = ?" for field in update_values
    )

    values = list(update_values.values())
    values.append(session_id)

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            f"""
            UPDATE agent_sessions
            SET {assignments}
            WHERE session_id = ?
            """,
            values
        )

        if cursor.rowcount == 0:
            raise ValueError("Session not found.")

    return get_session(session_id)
