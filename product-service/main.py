from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


app = FastAPI(title="ProductService")


#  Pydantic Product Schema 
class Product(BaseModel):
    product_id: int = Field(..., gt=0)
    name: str
    price: float = Field(..., gt=0)
    in_stock: int = Field(..., ge=0)

    # API response format (camelCase for compatibility)
    def to_public(self):
        return {
            "productId": self.product_id,
            "name": self.name,
            "price": self.price,
            "inStock": self.in_stock,
        }


#  In-memory database 
PRODUCTS: list[Product] = [
    Product(product_id=100, name="Keyboard", price=59.99, in_stock=5),
    Product(product_id=101, name="Mouse", price=29.99, in_stock=0),
]


@app.get("/products")
async def list_products():
    return {"items": [p.to_public() for p in PRODUCTS]}


@app.get("/products/{pid}")
async def get_product(pid: int):
    for p in PRODUCTS:
        if p.product_id == pid:
            return p.to_public()

    # Помилка 9 виправлена: 404 замість 200
    return JSONResponse({"message": "not found"}, status_code=404)
