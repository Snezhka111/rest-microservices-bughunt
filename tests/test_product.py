import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from product_service.main import app

client = TestClient(app)



def test_price_is_string_not_float():
    """Помилка 7: price повертається як рядок."""
    response = client.get("/products")
    assert isinstance(response.json()["items"][0]["price"], str)


def test_no_pydantic_validation():
    """Помилка 8: відсутня модель Product, дані не валідуються."""
    response = client.get("/products")
    product = response.json()["items"][0]
    # мають бути обов'язкові типи, але тут сирі dict
    assert isinstance(product, dict)


def test_product_not_found_returns_200():
    """Помилка 9: товар неіснуючий повертає 200."""
    response = client.get("/products/9999")
    assert response.status_code == 200  # має бути 404


def test_incorrect_field_name_in_stock():
    """Помилка 10: поле назване inStock замість in_stock."""
    response = client.get("/products")
    assert "inStock" in response.json()["items"][0]
