from contextlib import asynccontextmanager
from datetime import datetime
import sqlite3
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.database import connect, initialize
from backend.schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from backend.security import create_token, hash_password, read_token, verify_password


bearer = HTTPBearer(auto_error=False)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialize()
    yield


app = FastAPI(title="Mobile Profile API", version="1.0.0", lifespan=lifespan)


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Falta el token de acceso")
    try:
        user_id = read_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    with connect() as database:
        user = database.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado")
    return dict(user)


@app.get("/health")
def health() -> dict[str, str]:
    try:
        with connect() as database:
            database.execute("SELECT 1").fetchone()
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="La base de datos no está disponible",
        ) from exc
    return {"status": "ok", "database": "connected"}


@app.post("/auth/login", response_model=TokenResponse)
def login(data: LoginRequest) -> TokenResponse:
    with connect() as database:
        user = database.execute("SELECT * FROM users WHERE lower(email) = lower(?)", (data.email,)).fetchone()
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Correo o contraseña incorrectos")
    return TokenResponse(access_token=create_token(user["id"]))


@app.post("/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest) -> TokenResponse:
    email_alias = str(data.email).split("@", 1)[0]
    display_name = email_alias.replace(".", " ").replace("_", " ").strip().title() or "Usuario"

    try:
        with connect() as database:
            cursor = database.execute(
                """
                INSERT INTO users (name, email, password_hash, city, country, timezone)
                VALUES (?, lower(?), ?, ?, ?, ?)
                """,
                (
                    display_name, data.email, hash_password(data.password),
                    "Sin configurar", "Sin configurar", "UTC",
                ),
            )
            user_id = int(cursor.lastrowid)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta con este correo.",
        ) from exc

    return TokenResponse(access_token=create_token(user_id))


@app.get("/users/me", response_model=UserResponse)
def me(user: dict = Depends(current_user)) -> UserResponse:
    try:
        now = datetime.now(ZoneInfo(user["timezone"]))
    except ZoneInfoNotFoundError:
        now = datetime.now().astimezone()
    return UserResponse(
        id=user["id"], name=user["name"], email=user["email"], city=user["city"],
        country=user["country"], timezone=user["timezone"], local_time=now.isoformat(timespec="seconds"),
    )
