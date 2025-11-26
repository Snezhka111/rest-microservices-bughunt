import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from order_service.main import app
import order_service.main as svc

client = TestClient(app)



def test_auth_not_valid_but_order_created():
    """Помилка 11: ігнорування статусу AUTH."""
    response = client.post("/orders", json={"productId": 100, "qty": 1},
                           headers={"Authorization": "Bearer WRONG"})
    assert response.status_code == 201  # має бути 401


def test_product_not_checked_order_created():
    """Помилка 12: ORDER не перевіряє існування товару."""
    response = client.post("/orders", json={"productId": 9999, "qty": 1},
                           headers={"Authorization": "Bearer fake-token-for-a"})
    assert response.status_code == 201  # має бути 404


def test_in_stock_not_checked():
    """Помилка 13: можна купити товар з inStock = 0."""
    response = client.post("/orders", json={"productId": 101, "qty": 1},
                           headers={"Authorization": "Bearer fake-token-for-a"})
    assert response.status_code == 201  # має бути 400


def test_qty_can_be_zero_or_negative():
    """Помилка 14: ORDER приймає qty <= 0."""
    r = client.post("/orders", json={"productId": 100, "qty": 0},
                    headers={"Authorization": "Bearer fake-token-for-a"})
    assert r.status_code == 201  # має бути 400


def test_payload_is_raw_dict():
    """Помилка 15: payload не використовує Pydantic модель."""
    response = client.post("/orders",
                           json={"productId": 100, "qty": 1},
                           headers={"Authorization": "Bearer fake-token-for-a"})
    # payload = dict, що показує баг
    assert response.status_code == 201


def test_payload_not_validated():
    """Помилка 16: productId може бути рядком."""
    r = client.post("/orders",
                    json={"productId": "AAA", "qty": 1},
                    headers={"Authorization": "Bearer fake-token-for-a"})
    assert r.status_code == 201  # має бути 422 або 400


def test_order_created_even_if_product_service_fails():
    """Помилка 17: ігнорується відповідь від PRODUCT_URL."""
    # Підроблений неправильний PRODUCT_URL:
    svc.PRODUCT_URL = "http://127.0.0.1:9999"  # сервіс гарантовано недоступний

    r = client.post("/orders",
                    json={"productId": 100, "qty": 1},
                    headers={"Authorization": "Bearer fake-token-for-a"})
    assert r.status_code == 201  # має бути 503


def test_order_created_before_validation():
    """Помилка 18: замовлення створюється ДО перевірок."""
    before = len(svc.ORDERS)
    client.post("/orders",
                json={"productId": 9999, "qty": 1},
                headers={"Authorization": "Bearer fake-token-for-a"})
    after = len(svc.ORDERS)
    assert after == before + 1  # це помилка
