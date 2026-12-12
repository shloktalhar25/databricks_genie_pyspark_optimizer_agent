
from backend.storage.execution_history import (
    get_recent_executions,
    get_execution_by_id,
    get_execution_statistics
)

# 1. Retrieve recent executions
recent = get_recent_executions(limit=5)

print("\nRECENT EXECUTIONS")

for execution in recent:
    print({
        "execution_id": execution["execution_id"],
        "runtime": execution["execution_time_seconds"],
        "jobs": execution["job_count"],
        "stages": execution["stage_count"]
    })


# 2. Retrieve a particular execution
if recent:
    execution_id = recent[0]["execution_id"]

    details = get_execution_by_id(execution_id)

    print("\nEXECUTION DETAILS")
    print(details)


# 3. Historical statistics
statistics = get_execution_statistics()

print("\nEXECUTION STATISTICS")
print(statistics)
