from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi import Query

from app.core.logger import logger
from app.database import SessionLocal
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductResponse
from app.dependencies import (
    get_current_user,
    require_admin
)

router = APIRouter()

# Database Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CREATE PRODUCT
@router.post("/products", response_model=ProductResponse)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):

    logger.info("Creating product")

    db_product = Product(
        name=product.name,
        sku=product.sku,
        price=product.price,
        quantity=product.quantity
    )

    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    logger.info("Product created successfully")

    return db_product


# GET ALL PRODUCTS WITH SEARCH, FILTERING & PAGINATION
@router.get("/products", response_model=list[ProductResponse])
def get_products(
    search: str = None,
    min_price: float = None,
    max_price: float = None,
    low_stock: bool = False,
    page: int = 1,
    limit: int = 5,
    db: Session = Depends(get_db)
):

    query = db.query(Product)

    # SEARCH BY NAME
    if search:
        query = query.filter(
            Product.name.ilike(f"%{search}%")
        )

    # MIN PRICE
    if min_price is not None:
        query = query.filter(
            Product.price >= min_price
        )

    # MAX PRICE
    if max_price is not None:
        query = query.filter(
            Product.price <= max_price
        )

    # LOW STOCK FILTER
    if low_stock:
        query = query.filter(
            Product.quantity < 5
        )

    # PAGINATION
    offset = (page - 1) * limit

    products = query.offset(offset).limit(limit).all()

    return products


    # SEARCH PRODUCTS
@router.get("/products/search", response_model=list[ProductResponse])
def search_products(
    name: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db)
):

    query = db.query(Product)

    if name:
        query = query.filter(
            Product.name.ilike(f"%{name}%")
        )

    if min_price is not None:
        query = query.filter(
            Product.price >= min_price
        )

    if max_price is not None:
        query = query.filter(
            Product.price <= max_price
        )

    return query.all()

# GET PRODUCT BY ID
@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


# UPDATE PRODUCT
@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    updated_product: ProductCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    product.name = updated_product.name
    product.sku = updated_product.sku
    product.price = updated_product.price
    product.quantity = updated_product.quantity

    db.commit()
    db.refresh(product)

    return product


# DELETE PRODUCT
@router.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(product)
    db.commit()

    return {"message": "Product deleted successfully"}