from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="UGW Core API",
    description="Control-plane API for Project Unlimited GPU Works.",
    version="0.1.0",
)

# Temporary development setting. Restrict this to the deployed frontend
# domain before enabling authenticated browser workflows.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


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
