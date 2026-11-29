from fastapi import APIRouter

router = APIRouter(prefix="/orders", tags=["orders"])

@router.get("/")
def get_orders():
    return [{"id": 1, "item": "Laptop"}]

@router.get("/{order_id}")
def get_order(order_id: int):
    return {"id": order_id, "item": "Laptop"}
