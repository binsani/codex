from datetime import datetime
from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class CaseCreate(BaseModel):
    case_number: str
    title: str


class CaseRead(BaseModel):
    id: int
    case_number: str
    title: str
    created_by: int
    created_at: datetime


class UploadRead(BaseModel):
    id: int
    case_id: int
    filename: str
    mime_type: str
    sha256: str
    size_bytes: int
    parse_status: str
    uploaded_at: datetime
