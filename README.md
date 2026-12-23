# Project Unlimited GPU Works (UGW)

UGW is an experimental distributed-computing platform for coordinating independent compute workers and AI swarm workloads.

## Initial architecture

- **API:** FastAPI
- **Hosting:** Render (free web service for development)
- **Frontend:** React (next stage)
- **Database:** PostgreSQL (next stage)
- **Queue:** Redis (next stage)
- **Workers:** Python clients on machines and providers that permit this workload

## Current milestone

Deploy a minimal API and verify its health endpoint before adding worker registration, resource telemetry, task scheduling, persistence, and the React dashboard.

## Important limitations

- The first deployment is a prototype, not a production distributed-compute network.
- Render free web services may sleep after inactivity and have limited resources.
- Do not put passwords, API keys, provider credentials, or private tokens in this repository.
- Do not expose database or Redis ports publicly.
- Compute from different machines is coordinated through tasks; their GPUs and VRAM do not automatically become one pooled GPU.

## Local development

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000/api/health
