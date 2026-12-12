# Agentic SparkOps

**An AI-powered PySpark notebook IDE for analyzing and optimizing Spark code.**

Agentic SparkOps combines a local PySpark execution environment, performance profiling, an AI optimization agent, retrieval-augmented generation (RAG), and persistent execution/session memory. Developers can write and run PySpark code in notebook-style cells, ask the agent to analyze a cell, review its suggested replacement, and explicitly accept the optimized code.

> **Project status:** Proof of concept (POC). The optimizer generates recommendations; performance improvements must be validated by running and benchmarking the code in the target environment.

---
Project Aim
The aim of Agentic SparkOps is to reduce the cost of running PySpark workloads on cloud platforms while maintaining acceptable query performance.

Cloud Spark jobs can become expensive due to inefficient joins, unnecessary shuffles, excessive repartitioning, and inefficient resource utilization.

Our goal is to build an AI-powered, cost-aware optimization assistant that analyzes PySpark code and recommends improvements by considering three important factors:
1. Budget: Minimize unnecessary cloud compute and resource consumption.
2. Performance: Improve query execution efficiency and reduce execution time.
3. Resource utilization: Avoid unnecessary data movement, memory usage, and processing overhead.
By combining Spark profiling, RAG-based optimization knowledge, execution history, and AI agents, Agentic SparkOps aims to help data engineers make better cost-versus-performance decisions before running workloads at scale.

---

## Table of Contents

- [What It Does](#what-it-does)
- [Features](#features)
- [How It Works](#how-it-works)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configure Environment Variables](#configure-environment-variables)
- [Run the Application](#run-the-application)
- [Use the Optimizer](#use-the-optimizer)
- [API Endpoints](#api-endpoints)
- [Current Scope and Limitations](#current-scope-and-limitations)

---

## What It Does

Spark performance tuning often requires developers to understand joins, shuffles, partitioning, aggregations, caching, Adaptive Query Execution (AQE), and execution plans.

Agentic SparkOps provides an AI-assisted workflow for reviewing PySpark code:

1. Write PySpark code in a notebook cell.
2. Run the cell and inspect its output and profiling metrics.
3. Select **Analyze & Optimize** to send the cell's code to the AI agent.
4. Review the agent's findings, assumptions, and proposed code.
5. Select **Accept & Replace** to put the proposed code into the cell.
6. Run the updated cell manually and inspect its performance.

The agent does not automatically execute or replace the user's code.

## Features

### Notebook-style PySpark IDE
- Create and delete code cells.
- Write and execute PySpark code.
- View cell output.
- Analyze and optimize individual cells.

### Spark execution and profiling
The backend runs PySpark locally and collects execution information where available, including:
- Execution duration.
- Spark job and stage counts.
- Shuffle read and write.
- Memory and disk spill.
- Executor runtime.
- Input and output size.

Spark uses lazy evaluation, so transformations that do not trigger an action may not create a Spark job or produce meaningful execution metrics.

### AI-powered code optimization
The AG2 Classic agent uses the Groq API to analyze submitted PySpark code and return a structured response containing:
- A summary of the analysis.
- Identified problems.
- Optimization recommendations and explanations.
- Proposed optimized code.
- Assumptions.
- Expected impact, expressed qualitatively rather than as a guaranteed speedup.

### RAG knowledge base
A local ChromaDB collection stores content from Spark optimization documents. Sentence Transformers generate embeddings, and the agent can retrieve relevant material when analyzing code.

The knowledge documents cover:
- Spark joins.
- Shuffle optimization.
- AQE and data skew.
- Caching and persistence.

### Persistent memory
SQLite is used for two distinct kinds of context:

- **Execution history:** records notebook execution details and profiling information for later retrieval.
- **Session memory:** stores current session context, metrics, identified problems, optimization candidates, approval status, and agent notes.

These memory sources help provide context beyond the code in the current request.

### User-controlled replacement
The agent returns a proposed replacement. The user must select **Accept & Replace** to update the cell. The user then runs the code manually.

---

## How It Works

At a high level, the application follows this flow:

```text
                         USER
                           |
                           v
                  Notebook IDE (Browser)
                           |
                +----------+-----------+
                |                      |
                v                      v
           Run Cell              Analyze & Optimize
                |                      |
                v                      v
          FastAPI Backend         FastAPI Backend
                |                      |
                v                      v
           PySpark Engine          AG2 Agent
                |                      |
                v             +--------+---------+
           Spark Profiler      |        |         |
                |              v        v         v
                v             RAG   Execution   Session
        Execution History   ChromaDB  Memory    Memory
                               |        |         |
                               +--------+---------+
                                        |
                                        v
                                     Groq LLM
                                        |
                                        v
                              Structured Optimization
                                        |
                                        v
                              Notebook Optimization UI
                                        |
                                        v
                               Accept & Replace
```

The agent has access to tools for searching Spark knowledge, retrieving recent executions and execution details, reading the current session, and updating session context.

---

## Technology Stack

| Area | Technology | Role |
|---|---|---|
| Backend API | Python, FastAPI | Application endpoints and orchestration |
| Distributed processing | PySpark | Local Spark execution |
| AI agent framework | AG2 Classic | Agent and tool orchestration |
| LLM provider | Groq | Language model inference |
| Vector database | ChromaDB | Persistent vector storage and retrieval |
| Embeddings | Sentence Transformers | Document embeddings |
| Relational storage | SQLite | Execution history and session memory |
| Frontend | HTML, CSS, JavaScript | Notebook-style user interface |

---

## Project Structure

The main project components are organized as follows:

```text
Agent_Genie/
├── backend/
│   ├── main.py
│   ├── spark_session.py
│   ├── profiler.py
│   ├── agents/
│   │   ├── llm_config.py
│   │   ├── memory_tools.py
│   │   ├── sparkops_agent.py
│   │   └── agent_service.py
│   ├── knowledge/
│   │   ├── ingest.py
│   │   ├── retrieval.py
│   │   └── documents/
│   │       ├── joins.md
│   │       ├── shuffle_optimization.md
│   │       ├── aqe_and_skew.md
│   │       └── caching.md
│   └── storage/
│       ├── execution_history.py
│       └── session_memory.py
├── data/
│   └── vectorstore/          # Generated local ChromaDB data
├── frontend/
│   └── index.html
├── requirements.txt
├── .env                      # Local secrets; do not commit
└── .gitignore
```

Local SQLite databases may also be created under `data/` when the application runs. Generated databases and the local vectorstore are runtime data, not source files.

---

## Getting Started

### Prerequisites

Install or prepare:

- Python compatible with the versions of PySpark and the packages in `requirements.txt`.
- Java compatible with your installed PySpark version.
- Git (optional, for cloning the repository).
- A Groq API key.

This POC was developed and tested in a local Windows environment. Spark/Java compatibility and Windows-specific Hadoop warnings may vary by machine.

### 1. Clone the repository

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Agent_Genie
```

If you already have the project locally, open PowerShell in the project directory instead.

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

On macOS or Linux, activate it with:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root. See [Configure Environment Variables](#configure-environment-variables).

### 5. Prepare the knowledge base

The project includes Spark optimization documents under `backend/knowledge/documents/` and an ingestion module at `backend/knowledge/ingest.py`.

Run the knowledge ingestion process using the entry point provided by that module. It should create or populate the local ChromaDB collection in `data/vectorstore/`. The vectorstore is generated locally and is not required to be committed to Git.

---

## Configure Environment Variables

Create `.env` in the project root:

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Use a model currently available to your Groq account if the example model is unavailable.

**Security:** Never commit `.env` or paste your API key into source code. The repository should contain no real credentials.

---

## Run the Application

### 1. Start the FastAPI backend

From the project root, with the virtual environment activated:

```powershell
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

The backend initializes the local Spark session and exposes the application API.

You can open the interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

If port `8000` is already in use on Windows, inspect the process using that port before starting another server:

```powershell
netstat -ano | findstr :8000
```

### 2. Open the frontend

Open `frontend/index.html` in a browser.

The frontend currently calls the backend at:

```text
http://127.0.0.1:8000
```

Keep the backend running while using the notebook.

---

## Use the Optimizer

1. Open the notebook interface.
2. Add a cell and enter PySpark code.
3. Select **Run** to execute the code and view its output and available profiling metrics.
4. Select **Analyze & Optimize** to send the cell code to the agent.
5. Review the summary, identified problems, recommendations, assumptions, and proposed code.
6. Select **Accept & Replace** if you want to replace the cell contents.
7. Select **Run** yourself to execute the proposed code and inspect the results.

**Important:** The optimizer does not execute the proposed code automatically. Review the generated code before accepting it, and validate that it preserves the required business logic.

---

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/execute` | Execute a PySpark code cell and return output and profiling information |
| `GET` | `/spark-status` | Retrieve Spark session status |
| `POST` | `/agent/analyze` | Run the agent's general session analysis workflow |
| `POST` | `/agent/optimize` | Analyze submitted cell code and return an optimization response |

For request schemas and interactive testing, use the FastAPI documentation at `/docs`.

---

## Current Scope and Limitations

Agentic SparkOps is a proof of concept, not a production Spark optimizer.

- Optimization recommendations depend on the code, retrieved knowledge, available execution history, and session context.
- Broadcast joins should only be used when table sizes and available memory justify them. The agent may state assumptions when actual statistics are unavailable.
- Expected impact is qualitative. No exact speedup or cost saving is guaranteed.
- Actual performance depends on data size, file layout, Spark configuration, cluster resources, and workload characteristics.
- The user should validate output correctness and benchmark accepted changes.
- The current setup is a local, single-user-oriented prototype; production authentication, isolation, deployment, and multi-user session management are outside the current scope.
- The frontend uses a local backend URL. Update its API configuration if deploying the backend elsewhere.

### Possible Future Improvements

- Original-versus-optimized benchmark comparison.
- Spark physical execution plan analysis.
- More workload-aware recommendations using table statistics.
- Side-by-side code comparison and improved syntax highlighting.
- Multi-notebook and multi-user session management.
- Stronger automated validation of output equivalence.

---

## Project Goal

The goal of Agentic SparkOps is to explore how AI agents, RAG, persistent memory, and Spark profiling can work together to assist developers with PySpark performance optimization—while keeping code execution and replacement under the developer's control.
