from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def auth_headers():
    resp = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200


def test_create_case_and_upload_csv(tmp_path):
    headers = auth_headers()
    case_resp = client.post("/cases", json={"case_number": "EFCC-001", "title": "Test Case"}, headers=headers)
    assert case_resp.status_code == 200
    case_id = case_resp.json()["id"]

    files = {"file": ("statement.csv", b"date,amount\n2025-01-01,100", "text/csv")}
    upload_resp = client.post(f"/cases/{case_id}/uploads", files=files, headers=headers)
    assert upload_resp.status_code == 200
    body = upload_resp.json()
    assert body["parse_status"] == "queued"
    assert len(body["sha256"]) == 64


def test_reject_unsupported_file_type():
    headers = auth_headers()
    case_resp = client.post("/cases", json={"case_number": "EFCC-002", "title": "Type Test"}, headers=headers)
    case_id = case_resp.json()["id"]

    files = {"file": ("malware.exe", b"MZ", "application/octet-stream")}
    response = client.post(f"/cases/{case_id}/uploads", files=files, headers=headers)
    assert response.status_code == 400
