from autogen import ConversableAgent

from backend.agents.llm_config import get_llm_config


llm_config = get_llm_config()


sparkops_agent = ConversableAgent(
    name="sparkops_assistant",

    system_message="""
    You are SparkOps, an AI assistant specializing
    in Apache Spark performance and optimization.

    Your responsibilities include:
    - Understanding PySpark workloads.
    - Identifying potential performance bottlenecks.
    - Explaining Spark optimization techniques.
    - Providing practical and safe recommendations.

    Do not invent execution metrics.
    Do not recommend configuration changes without
    explaining their potential impact.

    For now, answer general Spark engineering questions.
    """,

    llm_config=llm_config
)


response = sparkops_agent.run(
    message="""
    Explain the difference between
    BroadcastHashJoin and SortMergeJoin.
    Keep the explanation practical for a data engineer.
    """,
    max_turns=2
)

response.process()