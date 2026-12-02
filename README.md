# AI-Native Full-Stack & Autonomous Agent Platform

An enterprise-grade automation ecosystem built with **FastAPI**, **PostgreSQL (`pgvector`)**, **n8n AI Agents (Google Gemini)**, and **Nginx Reverse Proxy**, orchestrated via **Docker Compose**.

## System Architecture

```text
+-------------------+       HTTPS / HTTP (Port 80)       +------------------------+

|  SwiftUI iOS App  | ---------------------------------> |  Nginx Reverse Proxy   |
| (Command Center)  |                                    |     (nginx:alpine)     |
+-------------------+                                    +------------------------+

                                                              |              |
                                 /api/v1/*                    |              |  /webhook/*
                     +----------------------------------------+              +--------------------+
                     v                                                                            v
+----------------------------------------+                                    +------------------------------------+

|           FastAPI Gateway              | <--- HTTP Tool Calling (CRUD/RAG) -|       n8n Agent Orchestrator       |
|   (Python + SQLModel + OAuth2 JWT)     |                                    |  (Google Gemini + Window Memory)   |
+----------------------------------------+                                    +------------------------------------+
                     |
                     | SQL / Cosine Vector (<=>)
                     v
+----------------------------------------+

|    PostgreSQL + pgvector Database      |
|        (pgvector/pgvector:pg16)        |
+----------------------------------------+
```

### Visual Architecture & Gateway Preview

#### 1. Autonomous CRUD & RAG Agent Pipeline (n8n + Google Gemini)
![n8n Autonomous CRUD Agent](docs/screenshots/n8n-workflow.png)

#### 2. GitHub Issue-to-PR SDLC Autopilot (n8n + Google Gemini)
![GitHub Issue-to-PR Autopilot](docs/screenshots/github-issue-to-pr-autopilot.png)

#### 3. FastAPI Secured Gateway & Full-CRUD Endpoints

| OAuth2 JWT Authentication & Health | Automation Engine (Full CRUD Routes) |
| :---: | :---: |
| <img src="docs/screenshots/fastapi-auth-gateway.png" width="420"> | <img src="docs/screenshots/fastapi-crud-endpoints.png" width="420"> |

### Core Components
* **Gateway (`nginx:alpine`):** Routes `/api/*` traffic to FastAPI and `/webhook/*` requests to n8n on Port 80.
* **API Core (`FastAPI + SQLModel`):** Asynchronous REST API with OAuth2 JWT Bearer authentication, OpenAPI/Swagger docs, and Pydantic v2 schema validation.
* **Persistence (`pgvector/pgvector:pg16`):** Unified relational and vector storage for authenticated users, automation task queues (`RAG_Search` and `Data_Extraction`), and `768`-dimensional document embeddings.
* **Agentic Orchestrator (`n8n` + Google Gemini):** Stateful webhook-driven AI agent utilizing window buffer session memory (`sessionId`) and dynamic HTTP tool-calling into FastAPI.

## Autonomous Agent Capabilities (Full CRUD)

The n8n and Google Gemini agent manages database tasks safely through multi-turn validation and chained tool execution:

* **Create (`POST /api/v1/tasks`):** Validates required fields (`agent_type`, `title`, `priority`) via conversational follow-ups before writing to PostgreSQL.
* **Read (`GET /api/v1/tasks`):** Queries, filters, counts, and summarizes queued tasks in real time.
* **Update (`PATCH /api/v1/tasks/{task_id}`):** Chains `list_tasks` with `update_task` to resolve task IDs by name and update task status or priority.
* **Delete (`DELETE /api/v1/tasks/{task_id}`):** Looks up exact task IDs before safely removing records from PostgreSQL.

## GitHub Issue-to-PR SDLC Autopilot (`n8n_workflows/GitHub Issue-to-PR Autopilot.json`)

An event-driven autonomous software engineering agent that turns GitHub Issues into reviewed Pull Requests while enforcing human-in-the-loop checkpoints:

* **Security & Anti-Loop Gate:** Validates incoming GitHub webhooks by repository owner (`sumitkapoor2511`), an opt-in `ai-autopilot` label, and an automated comment signature filter (`Automated by AI Autopilot`) to prevent unauthorized triggers and recursive webhook loops.
* **Clarification Before Coding:** Evaluates new issues using stateful session memory (`github-issue-<number>`) and pauses to post 2–3 targeted engineering questions in the issue comments whenever acceptance criteria are ambiguous.
* **Repository-Aware Execution:** Reads project standards (`docs/RULES.md`), fetches the latest `main` commit SHA, creates an isolated feature branch (`feat/issue-<number>-*`), and commits generated code strictly within that branch.
* **Automated Pull Request & Human Merge Gate:** Opens a Pull Request targeting `main` and posts the PR link back onto the GitHub Issue—leaving final diff inspection and merge approval to a human engineer.

## 🧠 Enterprise `pgvector` RAG PDF Knowledge Engine

In addition to task orchestration and autonomous GitHub PR generation, this platform includes a **100% self-hosted Retrieval-Augmented Generation (RAG) pipeline** powered by **PostgreSQL `pgvector`**, **FastAPI**, **Google Gemini (`gemini-embedding-001`)**, and **n8n**:

* **Unified Relational + Vector Storage (`pgvector/pgvector:pg16`):** Stores structured tasks, users, and L2-normalized `768`-dimensional document embeddings (`document_chunks`) in a single PostgreSQL instance.
* **Batch PDF Ingestion (`POST /api/v1/documents/upload`):** Parses multi-page PDFs (`pypdf`), splits content into overlapping chunks (`1200` chars / `200` overlap), and embeds up to 100 chunks per HTTP call via Gemini `batchEmbedContents`.
* **Cosine Similarity Search (`POST /api/v1/documents/search`):** Performs `<=>` vector distance queries to retrieve the top matching document passages with exact filenames, page numbers, and similarity scores.
* **Grounded n8n Agent Tool (`search_knowledge_base`):** Equips the autonomous n8n AI Agent to query indexed PDFs before answering technical questions and cite exact `[filename - Page X]` sources.

## Repository Structure

```text
ai-automation-platform/
├── app/                   # FastAPI application, SQLModel schemas, pgvector RAG service, and JWT auth
├── n8n_workflows/         # Exported n8n AI Agent workflows (CRUD, RAG Knowledge Base, GitHub PR Autopilot)
├── nginx/                 # Nginx reverse proxy routing configuration
├── .env.example           # Environment variables template (PostgreSQL, JWT, Gemini API key)
├── docker-compose.yml     # Multi-container orchestration (FastAPI, pgvector Postgres, n8n, Nginx)
├── Dockerfile             # FastAPI container build instructions
├── requirements.txt       # Python dependencies (FastAPI, SQLModel, pgvector, pypdf, httpx)
└── start-dev.sh           # One-click startup and health-check script for macOS
```

## Quick Start (< 60 Seconds)

1. **Configure Environment Secrets:**
   ```bash
   cp .env.example .env
   ```
2. **Launch the Full Stack:**
   ```bash
   docker compose up -d --build
   ```
   *(On macOS, you can also run `./start-dev.sh` to automatically start Docker Desktop, verify service health, and open both dashboards.)*
3. **Access Services:**
   * **FastAPI Swagger UI:** `http://localhost/docs`
   * **n8n Agent Orchestrator:** `http://localhost:5678` (import the workflow JSONs from `n8n_workflows/`, attach your Google Gemini API key, and toggle the workflows **Active**).

## Native iOS Client

This backend ecosystem pairs with a native **SwiftUI iOS Command Center** featuring iOS Keychain JWT persistence, real-time PostgreSQL task sync, mobile `pgvector` PDF ingestion, and conversational control over the n8n + Gemini AI Agent:

📱 **iOS Repository:** [ai-agent-command-center-ios](https://github.com/sumitkapoor2511/ai-agent-command-center-ios)
