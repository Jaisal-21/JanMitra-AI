from __future__ import annotations

import os
import sys

os.environ.setdefault("DATABASE_URL", "sqlite:///./janmitra.db")
os.environ.setdefault("DEMO_MODE", "true")

from fastapi.testclient import TestClient

from app.core.database import init_db
from app.main import app

init_db()
client = TestClient(app)


def _login(email: str, password: str) -> dict[str, str]:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_endpoint():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["schemes_loaded"] >= 45


def test_search_and_scheme_detail():
    r = client.get("/api/v1/schemes/search", params={"q": "engineering", "page_size": 10})
    assert r.status_code == 200
    assert r.json()["total"] >= 1
    first_id = r.json()["items"][0]["id"]
    d = client.get(f"/api/v1/schemes/{first_id}")
    assert d.status_code == 200
    assert "required_documents" in d.json()


def test_guest_eligibility_check_not_persisted():
    r = client.post("/api/v1/eligibility/check", json={
        "use_saved_profile": False,
        "profile": {
            "age": 20, "state": "Tamil Nadu", "is_student": True,
            "annual_family_income": 200000, "first_generation_graduate": True,
        },
    })
    assert r.status_code == 200
    body = r.json()
    assert body["persisted"] is False
    assert body["summary"]["meets_recorded_criteria"] >= 1


def test_citizen_journey_and_rbac():
    cit_headers = _login("citizen.demo@janmitra.org", "Citizen@123")
    dash = client.get("/api/v1/dashboard/summary", headers=cit_headers)
    assert dash.status_code == 200
    assert dash.json()["profile_completion_pct"] > 0

    recs = client.get("/api/v1/recommendations/", headers=cit_headers)
    assert recs.status_code == 200
    assert len(recs.json()["meets_recorded_criteria"]) >= 1

    fam = client.get("/api/v1/families/welfare-summary", headers=cit_headers)
    assert fam.status_code == 200
    assert fam.json()["household"]["member_count"] >= 1

    # Citizen must be forbidden from admin analytics!
    forbidden = client.get("/api/v1/admin/analytics", headers=cit_headers)
    assert forbidden.status_code == 403

    # Chat assistant
    chat = client.post("/api/v1/chat/", json={
        "message": "I am a third-year engineering student from Tamil Nadu, income 2 lakh, first graduate."
    }, headers=cit_headers)
    assert chat.status_code == 200
    assert chat.json()["extracted_fields"]["first_generation_graduate"] is True
    assert len(chat.json()["agent_trace"]) >= 5


def test_admin_analytics_and_policies():
    adm_headers = _login("admin.demo@janmitra.org", "Admin@123")
    r = client.get("/api/v1/admin/analytics", headers=adm_headers)
    assert r.status_code == 200
    assert r.json()["kpis"]["total_schemes"] >= 45
    assert r.json()["kpis"]["demo_schemes"] >= 15

    pol = client.get("/api/v1/admin/policies", headers=adm_headers)
    assert pol.status_code == 200
    assert len(pol.json()) >= 1


def test_direct_email_register_and_login():
    from app.core.database import SessionLocal
    from app.models.entities import User

    test_email = "direct.user.test@gmail.com"
    db = SessionLocal()
    existing = db.query(User).filter_by(email=test_email).first()
    if existing:
        db.delete(existing)
        db.commit()
    db.close()

    # 1. Register new real Gmail address directly (no OTP step)
    reg = client.post("/api/v1/auth/register", json={
        "full_name": "Kavya Krishnan",
        "email": test_email,
        "password": "StrongPassword@123",
        "preferred_language": "en",
        "consent_accepted": True,
    })
    assert reg.status_code == 201, reg.text
    body = reg.json()
    assert body["user"]["is_verified"] is True
    assert "access_token" in body

    # 2. Duplicate email check must return 409
    dup = client.post("/api/v1/auth/register", json={
        "full_name": "Duplicate",
        "email": test_email,
        "password": "StrongPassword@123",
        "preferred_language": "en",
        "consent_accepted": True,
    })
    assert dup.status_code == 409

    # 3. Direct login immediately succeeds
    login = client.post("/api/v1/auth/login", json={
        "email": test_email,
        "password": "StrongPassword@123",
    })
    assert login.status_code == 200, login.text
    token = login.json()["access_token"]

    # 4. Clean up test user via DELETE /users/me
    cleanup = client.delete("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert cleanup.status_code == 200

