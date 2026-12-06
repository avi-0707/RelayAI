# RelayAI

<p>
  <strong>Voice-enabled business workflows, backend orchestration, and real-time integrations.</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-111315?style=for-the-badge&logo=python&logoColor=D7FF64" alt="Python"/>
  <img src="https://img.shields.io/badge/FastAPI-111315?style=for-the-badge&logo=fastapi&logoColor=D7FF64" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/PostgreSQL-111315?style=for-the-badge&logo=postgresql&logoColor=D7FF64" alt="PostgreSQL"/>
  <img src="https://img.shields.io/badge/Redis-111315?style=for-the-badge&logo=redis&logoColor=D7FF64" alt="Redis"/>
</p>

> A modular backend project for connecting voice interactions, business workflows, and operational services.

---

## / 01 — What is here

The repository contains a FastAPI application with modules for:

- **API layer** — versioned endpoints under `/api/v1`
- **Voice integrations** — LiveKit and Vapi provider components
- **Workflow capabilities** — appointments, CRM, email, SMS, and calendar-oriented plugins
- **AI-assisted services** — agent, knowledge, and retrieval-related modules
- **Real-time updates** — WebSocket dashboard endpoint and event consumers
- **Platform services** — tenant context, billing, and database integration

The exact capabilities available at runtime depend on provider configuration and service availability.

## / 02 — Architecture at a glance

```text
Clients / Voice Providers
          |
          v
     FastAPI App
          |
    +-----+-------------------+
    |                         |
    v                         v
 Versioned API             WebSocket
    |                         |
    v                         v
 Domain Modules           Live Updates
    |
    +------ Voice / Agents / CRM / Calendar
    |
    +------ Knowledge / Retrieval
    |
    +------ Billing / Events
    |
    v
 PostgreSQL + Redis
```

## / 03 — Technology

| Area | Technologies |
|:--|:--|
| API | FastAPI, Uvicorn, Pydantic |
| Persistence | SQLAlchemy, PostgreSQL, Alembic |
| Async services | asyncpg, Redis, WebSockets |
| Voice | LiveKit integrations, Vapi integration |
| Testing | Pytest |
| Local orchestration | Docker Compose |

## / 04 — Run locally

### Prerequisites

- Python 3.12+
- PostgreSQL
- Redis
- Provider credentials only for the integrations you intend to use

### Install dependencies

```bash
git clone https://github.com/avi-0707/RelayAI.git
cd RelayAI

python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### Configure environment

Set the required configuration in a local, untracked `.env` file or your deployment environment. At minimum, configure a database URL and Redis URL appropriate for your setup. Add provider credentials only when using those integrations.

**Never commit `.env` files, API keys, passwords, signing secrets, or production connection strings.** Replace all development credentials before exposing an instance to the internet.

### Start the API

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Health response: `http://127.0.0.1:8000/`
- Interactive API docs: `http://127.0.0.1:8000/docs`
- WebSocket dashboard path: `/ws/dashboard/live`

Database and Redis services must be reachable for features that depend on them.

## / 05 — Security notice

**Important: this repository has previously contained committed environment configuration and credential-like defaults.**

Before using or deploying it:

1. Rotate any API keys, passwords, tokens, and signing secrets that may have been exposed.
2. Remove secrets from tracked files and clean Git history where appropriate.
3. Replace insecure fallback credentials in application configuration with required environment variables.
4. Restrict CORS origins and tenant identity assignment to trusted, authenticated flows.
5. Review logs, deployment variables, and provider dashboards for unauthorised use.

Removing a secret from the latest commit does not invalidate it or erase copies from Git history. Rotate first.

## / 06 — Project status

This README documents the repository structure and intended integration areas. It does not claim that every provider integration is configured, deployed, or production-ready. Verify the relevant environment, tests, and provider setup before relying on a feature.

---

<p><sub>OBSIDIAN SIGNAL · #111315 / #D7FF64 / #F3F4F0 / #777E87</sub></p>
