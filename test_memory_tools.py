from backend.agents.memory_tools import (
    search_spark_knowledge,
    get_recent_executions,
    get_execution_details,
    get_current_session,
    update_current_session
)

import json


# Layer 1: Knowledge Base
print("\n--- KNOWLEDGE BASE ---")

knowledge = search_spark_knowledge(
    "How can I reduce shuffle during Spark joins?"
)

print(knowledge)


# Layer 2: Execution Memory
print("\n--- EXECUTION HISTORY ---")

recent = json.loads(get_recent_executions(limit=3))

print(json.dumps(recent, indent=2))


# Layer 3: Current Session
print("\n--- SESSION MEMORY ---")

# Create a test session if you don't already have its ID.
from backend.storage.session_memory import (
    initialize_session_database,
    create_session
)

initialize_session_database()

session = create_session("AG2 Memory Integration Test")
session_id = session["session_id"]

print(get_current_session(session_id))


# Update session
print("\n--- UPDATE SESSION ---")

print(
    update_current_session(
        session_id,
        "identified_problems",
        '["Shuffle detected", "Join strategy needs investigation"]'
    )
)

print(get_current_session(session_id))