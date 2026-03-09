from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from app.core.config import settings
from app.api.auth.routes import router as auth_router
from app.api.doctor.patients_routes import router as patient_router
from app.api.doctor.encounter_routes import router as encounter_router
from app.api.doctor.note_routes import router as note_router
from app.api.doctor.coding_routes import router as coding_router
from app.api.doctor.dashboard_routes import router as dashboard_router
from app.api.doctor.discharge_routes import router as discharge_router
from app.api.doctor.prior_auth_routes import router as prior_auth_router
from app.api.admin.users_routes import router as admin_users_router
from app.api.admin.audit_routes import router as admin_audit_router
from app.api.admin.analytics_routes import router as admin_analytics_router


app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(patient_router)
app.include_router(encounter_router)
app.include_router(note_router)
app.include_router(coding_router)
app.include_router(dashboard_router)
app.include_router(discharge_router)
app.include_router(prior_auth_router)
app.include_router(admin_users_router)
app.include_router(admin_audit_router)
app.include_router(admin_analytics_router)

@app.get("/")
def health_check():
    return {"status": "ok"}

@app.get("/demo", include_in_schema=False)
def demo_page():
    with open("static/demo.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())