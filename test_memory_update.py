
from backend.agents.memory_tools import update_current_session
from backend.storage.session_memory import (
    initialize_session_database,
    create_session,
    get_session
)

initialize_session_database()

session = create_session("Memory Update Test")
session_id = session["session_id"]

# Test plain text
result = update_current_session(
    session_id,
    "identified_problems",
    "High execution time in join operation.\nUnnecessary repartition."
)

print("UPDATE RESULT:")
print(result)

# Verify saved data
print("\nSAVED SESSION:")
print(get_session(session_id))
