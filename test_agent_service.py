
from backend.agents.agent_service import analyze_with_sparkops
from backend.storage.session_memory import (
    initialize_session_database,
    create_session
)

initialize_session_database()

session = create_session("Agent Service Test")

response = analyze_with_sparkops(
    session_id=session["session_id"],
    prompt="Analyze my recent Spark executions and identify possible optimization opportunities."
)

print("\n========== AGENT RESPONSE ==========\n")
print(response)
