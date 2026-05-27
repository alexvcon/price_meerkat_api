from fastapi import FastAPI
from src.supermarkets.routers import router as supermarket_router
from src.products.routers import router as product_router
#from src.supermarketproduct.routers import router as supermarket_product_router


app = FastAPI(
    title="Supermarket's Price Tracker"
)

app.include_router(supermarket_router, prefix="/api/v1")
app.include_router(product_router, prefix="/api/v1")
#app.include_router(supermarket_product_router, prefix="/api/v1")
