from pydantic import BaseModel
from datetime import datetime


class StockTransaction(BaseModel):
    product_id: int
    quantity: int


class InventoryTransactionResponse(BaseModel):
    id: int
    product_id: int
    transaction_type: str
    quantity: int
    created_at: datetime

    class Config:
        from_attributes = True