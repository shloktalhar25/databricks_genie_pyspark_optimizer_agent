
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


# Database location
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "execution_history.db"


def initialize_database():
    """
    Create the execution history database and table.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS execution_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                execution_id TEXT UNIQUE,
                executed_at TEXT,

                cell_code TEXT,
                success INTEGER,
                output TEXT,

                execution_time_seconds REAL,
                job_count INTEGER,
                stage_count INTEGER,

                shuffle_read_mb REAL,
                shuffle_write_mb REAL,

                memory_spill_mb REAL,
                disk_spill_mb REAL,

                executor_runtime_ms INTEGER,

                profiling_json TEXT
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_execution_time
            ON execution_history(executed_at)
        """)

        connection.commit()


def save_execution(code, success, output, profiling):
    """
    Save one notebook cell execution and its profiling data.
    """

    if not profiling:
        return

    metrics = profiling.get("performance_metrics", {})

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            INSERT OR REPLACE INTO execution_history (
                execution_id,
                executed_at,
                cell_code,
                success,
                output,
                execution_time_seconds,
                job_count,
                stage_count,
                shuffle_read_mb,
                shuffle_write_mb,
                memory_spill_mb,
                disk_spill_mb,
                executor_runtime_ms,
                profiling_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            profiling.get("execution_id"),
            datetime.now(timezone.utc).isoformat(),
            code,
            int(success),
            output,
            profiling.get("execution_time_seconds", 0),
            profiling.get("job_count", 0),
            profiling.get("stage_count", 0),
            metrics.get("shuffle_read_mb", 0),
            metrics.get("shuffle_write_mb", 0),
            metrics.get("memory_spill_mb", 0),
            metrics.get("disk_spill_mb", 0),
            metrics.get("executor_runtime_ms", 0),
            json.dumps(profiling)
        ))

        connection.commit()


def get_recent_executions(limit=10):
    """
    Retrieve the most recent notebook executions.
    """

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT *
            FROM execution_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        records = [dict(row) for row in cursor.fetchall()]

    # Convert stored JSON back into Python dictionaries.
    for record in records:
        record["profiling"] = json.loads(
            record.pop("profiling_json")
        )

    return records


def get_execution_by_id(execution_id):
    """
    Retrieve one execution using its unique ID.
    """

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT *
            FROM execution_history
            WHERE execution_id = ?
        """, (execution_id,))

        record = cursor.fetchone()

    if record is None:
        return None

    result = dict(record)

    result["profiling"] = json.loads(
        result.pop("profiling_json")
    )

    return result


def get_execution_statistics():
    """
    Calculate historical execution statistics.
    """

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            SELECT
                COUNT(*) AS total_executions,
                SUM(success) AS successful_executions,
                AVG(execution_time_seconds) AS avg_execution_time,
                MAX(execution_time_seconds) AS max_execution_time,
                AVG(shuffle_read_mb) AS avg_shuffle_read,
                AVG(shuffle_write_mb) AS avg_shuffle_write,
                SUM(job_count) AS total_jobs,
                SUM(stage_count) AS total_stages
            FROM execution_history
        """)

        row = cursor.fetchone()

    return {
        "total_executions": row[0] or 0,
        "successful_executions": row[1] or 0,
        "avg_execution_time": round(row[2] or 0, 2),
        "max_execution_time": round(row[3] or 0, 2),
        "avg_shuffle_read_mb": round(row[4] or 0, 2),
        "avg_shuffle_write_mb": round(row[5] or 0, 2),
        "total_jobs": row[6] or 0,
        "total_stages": row[7] or 0
    }
