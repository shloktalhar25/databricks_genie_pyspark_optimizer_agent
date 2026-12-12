
import json

from backend.knowledge.retrieval import search_knowledge

from backend.storage.execution_history import (
    get_recent_executions as retrieve_recent_executions,
    get_execution_by_id
)

from backend.storage.session_memory import (
    get_session,
    update_session
)


def search_spark_knowledge(
    query: str,
    n_results: int = 3
) -> str:
    """
    Search Spark optimization knowledge using RAG.
    """

    results = search_knowledge(
        query=query,
        n_results=n_results
    )

    return json.dumps(results, indent=2)


def get_recent_executions(limit: int = 5) -> str:
    """
    Retrieve recent notebook executions and their metrics.
    """

    executions = retrieve_recent_executions(limit=limit)

    summaries = []

    for execution in executions:
        summaries.append({
            "execution_id": execution["execution_id"],
            "executed_at": execution["executed_at"],
            "cell_code": execution["cell_code"],
            "success": execution["success"],
            "execution_time_seconds": execution["execution_time_seconds"],
            "job_count": execution["job_count"],
            "stage_count": execution["stage_count"],
            "shuffle_read_mb": execution["shuffle_read_mb"],
            "shuffle_write_mb": execution["shuffle_write_mb"],
            "memory_spill_mb": execution["memory_spill_mb"],
            "disk_spill_mb": execution["disk_spill_mb"],
            "executor_runtime_ms": execution["executor_runtime_ms"]
        })

    return json.dumps(summaries, indent=2)


def get_execution_details(execution_id: str) -> str:
    """
    Retrieve complete details of a particular execution.
    """

    execution = get_execution_by_id(execution_id)

    if execution is None:
        return json.dumps({
            "error": "Execution not found."
        })

    return json.dumps(execution, indent=2)


def get_current_session(session_id: str) -> str:
    """
    Retrieve current agent session state.
    """

    session = get_session(session_id)

    if session is None:
        return json.dumps({
            "error": "Session not found."
        })

    return json.dumps(session, indent=2)


def update_current_session(
    session_id: str,
    field: str,
    value: str
) -> str:
    """
    Update one field in the current agent session.
    Handles both JSON and plain-text agent responses.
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

    if field not in allowed_fields:
        return json.dumps({
            "error": f"Unsupported session field: {field}"
        })

    json_fields = {
        "current_metrics",
        "identified_problems",
        "candidate_optimizations",
        "agent_notes"
    }

    try:
        if field in json_fields:

            try:
                value = json.loads(value)

            except json.JSONDecodeError:

                # Handle plain-text responses from the LLM
                if field == "current_metrics":
                    value = {"summary": value}

                else:
                    value = [
                        line.strip()
                        for line in value.splitlines()
                        if line.strip()
                    ]

        updated = update_session(
            session_id,
            **{field: value}
        )

        return json.dumps({
            "success": True,
            "field": field,
            "updated_session": updated
        }, indent=2)

    except Exception as error:
        return json.dumps({
            "error": str(error)
        })

