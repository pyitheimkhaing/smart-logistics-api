from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.product import Product
from app.models.inventory_transaction import InventoryTransaction
from app.schemas.inventory import StockTransaction
from app.dependencies import get_current_user
from app.dependencies import require_admin

from app.schemas.inventory import (
    StockTransaction,
    InventoryTransactionResponse
)

router = APIRouter()


# Database Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# STOCK IN API
@router.post("/inventory/stock-in")
def stock_in(
    transaction: StockTransaction,
    db: Session = Depends(get_db),
   current_user = Depends(require_admin)
):

    # Find product
    product = db.query(Product).filter(
        Product.id == transaction.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Increase stock
    product.quantity += transaction.quantity

    # Create transaction log
    inventory_log = InventoryTransaction(
        product_id=transaction.product_id,
        transaction_type="STOCK_IN",
        quantity=transaction.quantity
    )

    db.add(inventory_log)

    # Save changes
    db.commit()

    return {
        "message": "Stock added successfully",
        "new_quantity": product.quantity
    }

    # STOCK OUT API
@router.post("/inventory/stock-out")
def stock_out(
    transaction: StockTransaction,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):

    # Find product
    product = db.query(Product).filter(
        Product.id == transaction.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Check stock availability
    if product.quantity < transaction.quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock"
        )

    # Reduce stock
    product.quantity -= transaction.quantity

    # Create transaction log
    inventory_log = InventoryTransaction(
        product_id=transaction.product_id,
        transaction_type="STOCK_OUT",
        quantity=transaction.quantity
    )

    db.add(inventory_log)

    # Save changes
    db.commit()

    return {
        "message": "Stock removed successfully",
        "remaining_quantity": product.quantity
    }

    # GET PRODUCT TRANSACTION HISTORY
@router.get(
    "/inventory/history/{product_id}",
    response_model=list[InventoryTransactionResponse]
)
def get_inventory_history(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product.transactions