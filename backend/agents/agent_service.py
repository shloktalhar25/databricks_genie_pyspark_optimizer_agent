
from backend.agents.sparkops_agent import create_sparkops_agents
import json
import re

def analyze_with_sparkops(session_id: str, prompt: str):
    assistant, executor = create_sparkops_agents()

    message = f"""
    Current session ID: {session_id}

    User request:
    {prompt}
    """

    result = executor.initiate_chat(
        recipient=assistant,
        message=message,
        max_turns=10
    )

    # Find the assistant's latest response
    for entry in reversed(result.chat_history):

        if entry.get("name") == "sparkops_assistant":

            content = entry.get("content")

            if content and content.strip():

                return content.replace("TERMINATE", "").strip()

    return "The agent completed without producing a final response."



def optimize_spark_code(session_id: str, code: str):

    assistant, executor = create_sparkops_agents()

    message = f"""
    Current session ID: {session_id}

    USER'S CURRENT PYSPARK CODE:

    ```python
    {code}
    ```

    Analyze this code using all three memory layers.

    Identify performance problems and generate a complete
    optimized replacement.

    Preserve the original business logic and output.

    Do not execute the code or modify the notebook.

    Return the result in the JSON structure specified
    in your system instructions.
    """

    result = executor.initiate_chat(
        recipient=assistant,
        message=message,
        max_turns=12
    )

    # Extract the assistant's final response
    response_text = None

    for entry in reversed(result.chat_history):

        if entry.get("name") == "sparkops_assistant":

            content = entry.get("content")

            if content and content.strip():
                response_text = content.strip()
                break

    if not response_text:
        raise RuntimeError(
            "SparkOps did not produce an optimization response."
        )

    # Remove AG2 termination marker
    response_text = response_text.replace("TERMINATE", "").strip()

    # Remove Markdown JSON fences if present
    response_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response_text,
        flags=re.IGNORECASE
    ).strip()

    # Parse structured response
    try:
        optimized_result = json.loads(response_text)

    except json.JSONDecodeError:

        # Attempt to extract a JSON object from surrounding text
        start = response_text.find("{")
        end = response_text.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                "SparkOps returned an invalid JSON response."
            )

        optimized_result = json.loads(
            response_text[start:end + 1]
        )

    # Validate essential output
    if not optimized_result.get("optimized_code"):
        raise ValueError(
            "SparkOps did not provide optimized PySpark code."
        )

    return optimized_result
