import sqlite3

connection = sqlite3.connect(
    "data/execution_history.db"
)

cursor = connection.cursor()

cursor.execute("""
    SELECT
        execution_id,
        success,
        execution_time_seconds,
        job_count,
        stage_count,
        shuffle_read_mb
    FROM execution_history
    ORDER BY id DESC
""")

for row in cursor.fetchall():
    print(row)

connection.close()