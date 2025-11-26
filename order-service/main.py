import os
from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse
import httpx
from pydantic import BaseModel, Field


app = FastAPI(title="OrderService")

AUTH_URL = os.getenv("AUTH_URL", "http://localhost:8001")
PRODUCT_URL = os.getenv("PRODUCT_URL", "http://localhost:8002")

ORDERS: list[dict] = []

class OrderCreate(BaseModel):
    productId: int = Field(..., gt=0)
    qty: int = Field(..., gt=0)


@app.post("/orders")
async def create_order(data: OrderCreate, authorization: str | None = Header(default=None)):

    """
    Очікуваний payload: {"productId": int, "qty": int}
    """

    # 1) Базова перевірка payload і qty
    product_id = payload.get("productId")
    qty = payload.get("qty")

    # перевіряємо, що qty є і це додатне ціле
    if not isinstance(qty, int) or qty <= 0:
        return JSONResponse(
            {"error": "qty must be a positive integer"},
            status_code=400,
        )
 
    if product_id is None:
        return JSONResponse(
            {"error": "productId is required"},
            status_code=400,
        )

    # 2) Перевірка авторизації
    async with httpx.AsyncClient() as client:
        try:
            auth_resp = await client.get(
                f"{AUTH_URL}/whoami",
                headers={"Authorization": authorization or ""}
            )
        except Exception:
            return JSONResponse(
                {"error": "auth service unavailable"},
                status_code=503
            )

    if auth_resp.status_code != 200:
        return JSONResponse(
            {"error": "unauthorized"},
            status_code=401
        )

    # 3) Перевірка існування продукту та наявності (це ти вже додавала/додаси для 12–13)
    async with httpx.AsyncClient() as client:
        try:
            product_resp = await client.get(f"{PRODUCT_URL}/products/{product_id}")
        except Exception:
            return JSONResponse(
                {"error": "product service unavailable"},
                status_code=503
            )

    if product_resp.status_code != 200:
        return JSONResponse(
            {"error": "product not found"},
            status_code=404
        )

    product = product_resp.json()
    if product.get("inStock") == 0:
        return JSONResponse(
            {"error": "out of stock"},
            status_code=400
        )

    # 4) Створення замовлення тільки після ВСІХ перевірок
    order = {
        "order_id": len(ORDERS) + 1,
        "product_id": product_id,
        "quantity": qty,
        "status": "created",
    }

    ORDERS.append(order)
    return JSONResponse(order, status_code=201)


@app.get("/orders")
async def list_orders():
    return {"orders": ORDERS}
