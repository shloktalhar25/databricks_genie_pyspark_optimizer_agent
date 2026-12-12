
from backend.agents.sparkops_agent import create_sparkops_agents

from backend.storage.session_memory import (
    initialize_session_database,
    create_session
)


# Initialize and create a test session
initialize_session_database()

session = create_session("SparkOps Agent Test")
session_id = session["session_id"]


# Create AG2 agents
assistant, executor = create_sparkops_agents()


# Start conversation
chat_result = executor.initiate_chat(
    recipient=assistant,

    message=f"""
    Analyze my recent Spark executions.

    My current session ID is: {session_id}

    Please:

    1. Retrieve my recent execution history.
    2. Identify the most expensive Spark execution.
    3. Search the knowledge base for relevant optimization techniques.
    4. Explain what might be worth investigating.

    Save your identified problems and recommendations
    in the current session.

    Do not execute or modify any Spark workload.
    """,

    max_turns=8
)


print("\n========== SPARKOPS ANALYSIS ==========\n")

print(chat_result.chat_history[-1]["content"])
