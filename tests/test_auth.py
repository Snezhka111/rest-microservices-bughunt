import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from auth_service.main import app

client = TestClient(app)



def test_login_uses_get_instead_of_post():
    """Помилка 1: /login використовує GET замість POST."""
    response = client.post("/login", json={"email": "a", "password": "b"})
    assert response.status_code == 405  # /login очікує GET → це баг


def test_login_exposes_password_in_url():
    """Помилка 2: пароль передається у URL."""
    response = client.get("/login?email=a&password=b")
    # сам факт наявності параметра password = баг
    assert "password=b" in response.request.url


def test_login_returns_200_instead_of_401():
    """Помилка 3: неправильні логін-дані дають 200."""
    response = client.get("/login?email=a&password=wrong")
    assert response.status_code == 200  # має бути 401


def test_whoami_returns_200_without_token():
    """Помилка 4: /whoami без токена → 200."""
    response = client.get("/whoami")
    assert response.status_code == 200  # має бути 401


def test_whoami_accepts_any_token_prefix():
    """Помилка 5: не перевіряє коректність Bearer токена."""
    response = client.get("/whoami", headers={"Authorization": "Bearer abc"})
    assert response.status_code == 200


def test_token_is_not_secure_simple_string():
    """Помилка 6: токен — проста строка, не JWT."""
    response = client.get("/login?email=alice@example.com&password=alice123")
    token = response.json()["accessToken"]
    assert token.startswith("fake-token-for-")  # демонструємо факт небезпеки
