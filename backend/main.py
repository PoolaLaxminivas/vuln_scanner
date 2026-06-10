from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, users, sessions, assets, discovery, scanning, security_tests, risk, reports, remediation, dashboard, integrations
from middleware.rate_limit import setup_rate_limit
import os

app = FastAPI(title="Vulnerability Testing & Security Assessment System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

setup_rate_limit(app)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(sessions.router)
app.include_router(assets.router)
app.include_router(discovery.router)
app.include_router(scanning.router)
app.include_router(security_tests.router)
app.include_router(risk.router)
app.include_router(reports.router)
app.include_router(remediation.router)
app.include_router(dashboard.router)
app.include_router(integrations.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
