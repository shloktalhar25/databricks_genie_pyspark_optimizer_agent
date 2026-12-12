
from backend.storage.session_memory import (
    initialize_session_database,
    create_session,
    get_session,
    update_session
)


# Initialize database
initialize_session_database()


# Create a session
session = create_session("Retail ETL Optimization")

session_id = session["session_id"]

print("\nCREATED SESSION")
print(session)


# Add current execution information
update_session(
    session_id,
    current_execution_id="11c8c195a7e64a06aceae76aca4cd6f4",
    current_metrics={
        "execution_time_seconds": 8.16,
        "job_count": 2,
        "stage_count": 3,
        "shuffle_read_mb": 0.47,
        "shuffle_write_mb": 0.47
    },
    identified_problems=[
        "Shuffle operation detected"
    ],
    candidate_optimizations=[
        "Inspect physical execution plan before changing join strategy"
    ],
    approval_status="pending"
)


# Retrieve updated session
updated_session = get_session(session_id)

print("\nUPDATED SESSION")
print(updated_session)
