from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_products: int
    low_stock_products: int
    total_inventory_value: float