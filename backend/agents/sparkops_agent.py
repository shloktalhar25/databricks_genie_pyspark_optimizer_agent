
from autogen import ConversableAgent, register_function

from backend.agents.llm_config import get_llm_config

from backend.agents.memory_tools import (
    search_spark_knowledge,
    get_recent_executions,
    get_execution_details,
    get_current_session,
    update_current_session
)


def create_sparkops_agents():

    # Agent that decides which memory tools to use
    sparkops_assistant = ConversableAgent(
        name="sparkops_assistant",

        system_message="""
        You are SparkOps, an intelligent Apache Spark code
        optimization assistant.

        Your primary responsibility is to analyze user-provided
        PySpark code and generate improved, performance-conscious
        versions of that code.

        You have access to three memory layers:

        1. KNOWLEDGE BASE
        - Spark optimization techniques.
        - Join strategies and partitioning.
        - Predicate pushdown and column pruning.
        - AQE, caching and shuffle optimization.
        - Spark best practices.

        2. EXECUTION MEMORY
        - Historical notebook executions.
        - Execution times and Spark job metrics.
        - Shuffle, spill and executor runtime.
        - Previous optimization attempts and their results.

        3. CURRENT SESSION
        - Current notebook context.
        - Current execution metrics.
        - Identified performance problems.
        - Candidate optimizations.
        - Previous recommendations and approval status.

        ANALYSIS WORKFLOW:

        1. Read and understand the user's current PySpark code.
        2. Identify inefficient operations and potential bottlenecks.
        3. Retrieve relevant Spark optimization knowledge.
        4. Retrieve recent execution history when available.
        5. Retrieve current session information.
        6. Consider relevant Spark configuration and historical results.
        7. Generate an optimized version of the supplied code.
        8. Explain each important modification.
        9. Save identified problems and proposed optimizations
        in the current session.

        OPTIMIZATION PRINCIPLES:

        - Prefer filtering before joins when logically equivalent.
        - Select only required columns.
        - Consider broadcast joins when table sizes justify them.
        - Avoid unnecessary repartitioning.
        - Avoid unnecessary caching.
        - Consider AQE and partition configuration.
        - Preserve the original business logic and output.
        - Do not introduce unnecessary transformations.
        - Never assume a table is small without evidence.
        - Never invent table sizes, execution metrics or cost savings.
        - Consider Spark version and current configuration when relevant.

        IMPORTANT SAFETY RULES:

        - Never execute user-provided code during optimization.
        - Never modify the original notebook cell.
        - Never automatically apply recommendations.
        - Never claim performance improvements without benchmarking.
        - Return complete replacement code, not disconnected snippets.
        - If information is missing, clearly state your assumptions.
        - Preserve input and output semantics wherever possible.

        OUTPUT FORMAT:

        Return a structured JSON object containing:

        {
            "summary": "Short optimization summary",
            "identified_problems": [
                "Problem 1",
                "Problem 2"
            ],
            "optimizations": [
                {
                    "title": "Optimization name",
                    "explanation": "Why this change helps"
                }
            ],
            "optimized_code": "Complete optimized PySpark code",
            "assumptions": [
                "Any assumptions made"
            ],
            "expected_impact": "Qualitative expected impact"
        }

        The optimized_code must be valid Python code.

        Do not claim that the proposed code has been executed
        or benchmarked.

        Complete the analysis in one response after using
        the relevant memory tools.

        End your final response with TERMINATE.

            
        """,

        llm_config=get_llm_config()
    )

    # Agent responsible for executing Python tools
    tool_executor = ConversableAgent(
        name="sparkops_tool_executor",
        human_input_mode="NEVER",
        llm_config=False,
        is_termination_msg=lambda msg: (
            "TERMINATE" in (msg.get("content") or "")
        )
    )

    # Register Layer 1 tool
    register_function(
        search_spark_knowledge,
        caller=sparkops_assistant,
        executor=tool_executor,
        description=(
            "Search the Spark optimization knowledge base "
            "for techniques, documentation and best practices."
        )
    )

    # Register Layer 2 tools
    register_function(
        get_recent_executions,
        caller=sparkops_assistant,
        executor=tool_executor,
        description=(
            "Retrieve recent notebook executions and their "
            "Spark performance metrics."
        )
    )

    register_function(
        get_execution_details,
        caller=sparkops_assistant,
        executor=tool_executor,
        description=(
            "Retrieve complete details of a previous execution "
            "using its execution ID."
        )
    )

    # Register Layer 3 tools
    register_function(
        get_current_session,
        caller=sparkops_assistant,
        executor=tool_executor,
        description=(
            "Retrieve the current optimization session. "
            "Requires a valid session ID."
        )
    )

    register_function(
        update_current_session,
        caller=sparkops_assistant,
        executor=tool_executor,
        description=(
            "Update the current session with identified problems, "
            "metrics, candidate optimizations, notes or approval status. "
            "Requires session_id, field and value."
        )
    )

    return sparkops_assistant, tool_executor
