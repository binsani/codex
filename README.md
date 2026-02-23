# EFCC Secure Investigations API (MVP Bootstrap)

This repository now includes an initial backend MVP for the EFCC financial investigations web app.

## Implemented in this bootstrap
- JWT login endpoint with seeded admin user.
- Role-gated case creation endpoint.
- Secure statement upload endpoint with extension allowlist and file-size control.
- SHA-256 evidence hash generation and persisted upload metadata.
- Basic audit log writes for case creation and file uploads.
- Automated API tests for health, auth flow, upload success, and invalid file-type rejection.

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Default admin credentials:
- username: `admin`
- password: `admin123`

## Run tests
```bash
pytest
```
