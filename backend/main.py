from datetime import datetime, timezone
from os import getenv
from secrets import compare_digest
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="UGW Core API",
    description="Control-plane API for Project Unlimited GPU Works.",
    version="0.2.0",
)

# Temporary development setting. Restrict this to the deployed frontend
# domain before enabling authenticated browser workflows.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Prototype storage: registrations are lost when the service restarts.
workers = {}


class WorkerRegistration(BaseModel):
    worker_name: str = Field(min_length=1, max_length=80)
    operating_system: str = Field(min_length=1, max_length=80)
    architecture: str = Field(min_length=1, max_length=40)


registration_key_header = APIKeyHeader(
    name="X-UGW-Registration-Key",
    scheme_name="UGW Registration Key",
    description="Enter the registration key configured in the Render environment. Do not share it.",
    auto_error=False,
)


def require_registration_key(x_ugw_registration_key: str = Security(registration_key_header)):
    expected_key = getenv("UGW_REGISTRATION_KEY")
    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="Worker registration is not configured yet.",
        )
    if not x_ugw_registration_key or not compare_digest(
        x_ugw_registration_key.encode("utf-8"), expected_key.encode("utf-8")
    ):
        raise HTTPException(status_code=401, detail="Invalid registration key.")


@app.get("/")
def root():
    return {
        "project": "Project Unlimited GPU Works",
        "service": "UGW Core API",
        "status": "online",
        "version": app.version,
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "service": "ugw-core",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/workers/register", dependencies=[Depends(require_registration_key)])
def register_worker(worker: WorkerRegistration):
    worker_id = str(uuid4())
    registered_at = datetime.now(timezone.utc).isoformat()
    record = {
        "worker_id": worker_id,
        "worker_name": worker.worker_name,
        "operating_system": worker.operating_system,
        "architecture": worker.architecture,
        "status": "online",
        "registered_at": registered_at,
        "last_seen": registered_at,
    }
    workers[worker_id] = record
    return {"message": "Worker registered successfully.", "worker": record}


@app.get("/api/workers", dependencies=[Depends(require_registration_key)])
def list_workers():
    return {"count": len(workers), "workers": list(workers.values())}


class WorkerHeartbeat(BaseModel):
    cpu_percent: float | None = Field(default=None, ge=0, le=100)
    ram_total_gb: float | None = Field(default=None, ge=0)
    ram_available_gb: float | None = Field(default=None, ge=0)
    gpu_name: str | None = Field(default=None, max_length=120)
    gpu_vram_total_gb: float | None = Field(default=None, ge=0)
    gpu_vram_available_gb: float | None = Field(default=None, ge=0)
    current_task: str | None = Field(default=None, max_length=120)


@app.post(
    "/api/workers/{worker_id}/heartbeat",
    dependencies=[Depends(require_registration_key)],
)
def worker_heartbeat(worker_id: str, heartbeat: WorkerHeartbeat):
    worker = workers.get(worker_id)
    if worker is None:
        raise HTTPException(status_code=404, detail="Worker not found.")

    worker["last_seen"] = datetime.now(timezone.utc).isoformat()
    worker["status"] = "online"
    worker["resources"] = heartbeat.model_dump(exclude_none=True)
    return {"message": "Heartbeat received.", "worker": worker}


@app.get(
    "/api/workers/{worker_id}",
    dependencies=[Depends(require_registration_key)],
)
def get_worker(worker_id: str):
    worker = workers.get(worker_id)
    if worker is None:
        raise HTTPException(status_code=404, detail="Worker not found.")
    return worker
