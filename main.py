import os
import random
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, APIRouter, Depends, HTTPException, Query, Security
from fastapi.security import APIKeyHeader

API_KEY = os.getenv("API_KEY", "my-secret-key")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_key(key: str = Security(api_key_header)):
    if key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


app = FastAPI(
    title="Uber Eats Mock API",
    version="2.0",
    description="Mock REST API for Uber Eats Data Engineering Project",
)

# ---------- mock data ----------
random.seed(42)
now = datetime.now(timezone.utc)
CITIES = ["Bengaluru", "Mumbai", "Delhi", "Chennai", "Hyderabad"]
RESTAURANTS = ["Pizza Hub", "Burger Barn", "Spice Route", "Sushi Zen", "Taco Town"]


def ts(i, total=500):
    return (now - timedelta(minutes=5 * (total - i))).strftime("%Y-%m-%dT%H:%M:%SZ")


CUSTOMERS = [
    {"customer_id": i, "name": f"Customer {i}", "email": f"customer{i}@example.com",
     "city": random.choice(CITIES), "updated_at": ts(i)}
    for i in range(1, 101)
]
ORDERS = [
    {"order_id": i, "customer_id": random.randint(1, 100),
     "restaurant": random.choice(RESTAURANTS),
     "amount": round(random.uniform(8, 60), 2),
     "status": random.choice(["placed", "preparing", "delivered", "cancelled"]),
     "updated_at": ts(i)}
    for i in range(1, 501)
]
DELIVERIES = [
    {"delivery_id": i, "order_id": i, "driver": f"Driver {random.randint(1, 30)}",
     "status": random.choice(["assigned", "picked_up", "delivered"]),
     "updated_at": ts(i)}
    for i in range(1, 501)
]
PAYMENTS = [
    {"payment_id": i, "order_id": i,
     "method": random.choice(["card", "upi", "cash", "wallet"]),
     "amount": ORDERS[i - 1]["amount"],
     "status": random.choice(["paid", "pending", "failed"]),
     "updated_at": ts(i)}
    for i in range(1, 501)
]
TABLES = {"customers": CUSTOMERS, "orders": ORDERS,
          "deliveries": DELIVERIES, "payments": PAYMENTS}


# ---------- one router per table ----------
def make_router(name, data):
    router = APIRouter(prefix=f"/{name}", tags=[name.capitalize()],
                       dependencies=[Depends(verify_key)])

    @router.get("", summary=f"Get {name.capitalize()}")
    def get_items(since: str | None = None,
                  limit: int = Query(100, le=500),
                  offset: int = 0):
        rows = [r for r in data if since is None or r["updated_at"] > since]
        page = rows[offset:offset + limit]
        return {"total": len(rows), "count": len(page), "data": page}

    return router


for table_name, table_data in TABLES.items():
    app.include_router(make_router(table_name, table_data))


# ---------- other endpoints ----------
@app.get("/", summary="Home")
def home():
    return {"message": "Uber Eats Mock API is running"}


@app.get("/watermarks", tags=["Watermarks"], summary="Get Watermarks",
         dependencies=[Depends(verify_key)])
def get_watermarks():
    return {name: max(r["updated_at"] for r in rows) for name, rows in TABLES.items()}
