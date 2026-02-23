import hashlib
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select

from app.config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE_BYTES
from app.database import init_db, get_session, engine
from app.deps import require_roles
from app.models import User, Role, Case, Upload, AuditLog
from app.schemas import LoginRequest, Token, CaseCreate, CaseRead, UploadRead
from app.security import authenticate_user, create_access_token, hash_password

app = FastAPI(title="EFCC Secure Investigations API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    init_db()
    with Session(engine) as session:
        admin = session.exec(select(User).where(User.username == "admin")).first()
        if not admin:
            session.add(User(username="admin", password_hash=hash_password("admin123"), role=Role.admin))
            session.commit()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/login", response_model=Token)
def login(payload: LoginRequest, session: Annotated[Session, Depends(get_session)]) -> Token:
    user = authenticate_user(session, payload.username, payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    return Token(access_token=create_access_token(user.username))


@app.post("/cases", response_model=CaseRead)
def create_case(
    payload: CaseCreate,
    session: Annotated[Session, Depends(get_session)],
    current_user: Annotated[User, Depends(require_roles(Role.investigator, Role.supervisor, Role.admin))],
) -> Case:
    db_case = Case(case_number=payload.case_number, title=payload.title, created_by=current_user.id)
    session.add(db_case)
    session.commit()
    session.refresh(db_case)
    session.add(AuditLog(actor_id=current_user.id, action="create_case", resource_type="case", resource_id=str(db_case.id)))
    session.commit()
    return db_case


@app.post("/cases/{case_id}/uploads", response_model=UploadRead)
async def upload_statement(
    case_id: int,
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user: User = Depends(require_roles(Role.investigator, Role.supervisor, Role.admin)),
) -> Upload:
    case = session.get(Case, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    content = await file.read()
    size = len(content)
    if size == 0 or size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=400, detail="Invalid file size")

    digest = hashlib.sha256(content).hexdigest()
    target_path = UPLOAD_DIR / f"{digest}{ext}"
    target_path.write_bytes(content)

    record = Upload(
        case_id=case_id,
        filename=file.filename,
        mime_type=file.content_type or "application/octet-stream",
        sha256=digest,
        size_bytes=size,
        object_path=str(target_path),
        uploaded_by=current_user.id,
        parse_status="queued",
    )
    session.add(record)
    session.commit()
    session.refresh(record)

    session.add(
        AuditLog(
            actor_id=current_user.id,
            action="upload_statement",
            resource_type="upload",
            resource_id=str(record.id),
            metadata_json=f'{{"case_id": {case_id}}}',
        )
    )
    session.commit()

    return record
