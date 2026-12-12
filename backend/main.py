
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import traceback
from backend.profiler import start_profile, finish_profile

from backend.storage.execution_history import (
    initialize_database,
    save_execution
)
from backend.agents.agent_service import analyze_with_sparkops
from backend.storage.session_memory import get_session
from fastapi import HTTPException

from backend.spark_session import spark
from backend.agents.agent_service import optimize_spark_code


app = FastAPI(title="Agentic SparkOps")

# Initialize execution history database
initialize_database()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Shared namespace across notebook cells
notebook_namespace = {
    "spark": spark,
    "sc": spark.sparkContext
}


class CellRequest(BaseModel):
    code: str

class AgentRequest(BaseModel):
    session_id: str
    prompt: str

class OptimizeRequest(BaseModel):
    session_id: str
    code: str

@app.get("/")
def home():
    return {"status": "SparkOps backend running"}


@app.get("/spark-status")
def spark_status():
    return {
        "status": "connected",
        "spark_version": spark.version,
        "master": spark.sparkContext.master
    }




@app.post("/execute")
def execute_cell(request: CellRequest):
    output = StringIO()
    profile_context = start_profile(spark.sparkContext)

    success = True

    try:
        with redirect_stdout(output), redirect_stderr(output):
            exec(request.code, notebook_namespace)

    except Exception:
        success = False
        output.write(traceback.format_exc())

    # Collect profiling information
    profiling = finish_profile(
        spark.sparkContext,
        profile_context
    )

    # Save execution history
    try:
        save_execution(
            code=request.code,
            success=success,
            output=output.getvalue(),
            profiling=profiling
        )

    except Exception as storage_error:
        print(f"Storage warning: {storage_error}")

    return {
        "success": success,
        "output": output.getvalue(),
        "profiling": profiling
    }


@app.post("/agent/analyze")
def analyze_spark_workload(request: AgentRequest):

    print("\n[1] Agent API request received", flush=True)

    session = get_session(request.session_id)

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    print("[2] Session found. Starting AG2...", flush=True)

    try:
        response = analyze_with_sparkops(
            session_id=request.session_id,
            prompt=request.prompt
        )

        print("[3] AG2 response received", flush=True)

        return {
            "success": True,
            "session_id": request.session_id,
            "analysis": response
        }

    except Exception as error:
        print(f"[ERROR] {error}", flush=True)

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.post("/agent/optimize")
def optimize_notebook_cell(request: OptimizeRequest):

    print("\n[1] Code optimization request received", flush=True)

    session = get_session(request.session_id)

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    if not request.code.strip():
        raise HTTPException(
            status_code=400,
            detail="No PySpark code provided"
        )

    print("[2] Session found. Starting optimization...", flush=True)

    try:
        result = optimize_spark_code(
            session_id=request.session_id,
            code=request.code
        )

        print("[3] Optimization response received", flush=True)

        return {
            "success": True,
            "session_id": request.session_id,
            "original_code": request.code,
            "optimization": result
        }

    except Exception as error:
        print(f"[ERROR] Optimization failed: {error}", flush=True)

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
