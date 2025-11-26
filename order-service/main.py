import os
from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse
import httpx

app = FastAPI(title="OrderService")

AUTH_URL = os.getenv("AUTH_URL", "http://localhost:8001")
PRODUCT_URL = os.getenv("PRODUCT_URL", "http://localhost:8002")

ORDERS: list[dict] = []


@app.post("/orders")
async def create_order(payload: dict, authorization: str | None = Header(default=None)):
    """
    Очікуваний payload: {"productId": int, "qty": int}
    """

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

    product_id = payload.get("productId")

    async with httpx.AsyncClient() as client:
        try:
            product_resp = await client.get(f"{PRODUCT_URL}/products/{product_id}")
        except Exception:
            return JSONResponse(
                {"error": "product service unavailable"},
                status_code=503
            )

    if product_resp.status_code != 200:
        # товар не знайдено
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

    order = {
        "order_id": len(ORDERS) + 1,
        "product_id": payload.get("productId"),
        "quantity": payload.get("qty"),
        "status": "created",
    }

    ORDERS.append(order)
    return JSONResponse(order, status_code=201)


@app.get("/orders")
async def list_orders():
    return {"orders": ORDERS}
