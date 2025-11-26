import secrets
from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="AuthService")

# Простеньке "сховище" користувачів у пам'яті (для навчальних цілей)
USERS = {
    "alice@example.com": {"password": "alice123", "id": 1},
    "bob@example.com": {"password": "bob123", "id": 2},
}

TOKENS = {}


class LoginRequest(BaseModel):
    email: str
    password: str


@app.post("/login")
async def login(data: LoginRequest, response: Response):
    email = data.email
    password = data.password

    user = USERS.get(email)
    if not user or user["password"] != password:
        return JSONResponse(
            {"message": "invalid credentials"},
            status_code=401
        )

    token = secrets.token_urlsafe(32)
    TOKENS[token] = email

    return {"accessToken": token, "userId": user["id"]}


@app.get("/whoami")
async def whoami(authorization: str | None = None):
    """
    Стверджується, що токен подається як Bearer у заголовку Authorization.
    """

    if not authorization:
        return JSONResponse({"error": "missing or invalid token"}, status_code=401)

    # Строга перевірка префікса "Bearer"
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0] != "Bearer":
        return JSONResponse({"error": "invalid token prefix"}, status_code=401)

    token = parts[1]

    # Перевірка токена у внутрішньому сховищі
    email = TOKENS.get(token)
    if not email:
        return JSONResponse({"error": "invalid token"}, status_code=401)

    return {"email": email}

