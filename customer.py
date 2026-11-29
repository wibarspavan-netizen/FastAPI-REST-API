from fastapi import APIRouter

router = APIRouter(prefix="/customers", tags=["customers"])

@router.get("/")
def get_customers():
    return [{"id": 1, "name": "Ravi"}, {"id": 2, "name": "Priya"}]

@router.get("/{customer_id}")
def get_customer(customer_id: int):
    return {"id": customer_id, "name": "Ravi"}
