from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException
from app.database import engine, Base

from app.models.product import Product
from app.models.inventory_transaction import InventoryTransaction
from app.models.user import User

from app.routers.product import router as product_router
from app.routers.inventory import router as inventory_router
from app.routers.auth import router as auth_router
from app.routers.dashboard import router as dashboard_router
from app.routers.tasks import router as task_router

from app.core.exception_handler import (
    http_exception_handler,
    validation_exception_handler,
    generic_exception_handler
)


app = FastAPI()

app.add_exception_handler(
    HTTPException,
    http_exception_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    Exception,
    generic_exception_handler
)

app.include_router(product_router)
app.include_router(inventory_router)
app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(task_router)


@app.get("/")
def root():
    return {"message": "Smart Logistics API Running"}