import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import SessionLocal
from app.models.product import Product
from app.schemas.dashboard import DashboardStats
from app.redis_client import redis_client

router = APIRouter()


# DATABASE DEPENDENCY
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get(
    "/dashboard/stats",
    response_model=DashboardStats
)
def get_dashboard_stats(
    db: Session = Depends(get_db)
):

    # CHECK REDIS CACHE
    cached_stats = redis_client.get(
        "dashboard_stats"
    )

    if cached_stats:
        return json.loads(cached_stats)

    # TOTAL PRODUCTS
    total_products = db.query(Product).count()

    # LOW STOCK PRODUCTS
    low_stock_products = db.query(Product).filter(
        Product.quantity < 5
    ).count()

    # TOTAL INVENTORY VALUE
    total_inventory_value = db.query(
        func.sum(
            Product.price * Product.quantity
        )
    ).scalar()

    response_data = {
        "total_products": total_products,
        "low_stock_products": low_stock_products,
        "total_inventory_value":
            total_inventory_value or 0
    }

    # SAVE TO REDIS CACHE
    redis_client.set(
        "dashboard_stats",
        json.dumps(response_data),
        ex=60
    )

    return response_data