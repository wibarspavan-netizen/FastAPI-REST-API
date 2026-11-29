from fastapi import FastAPI
import orders
import customer

app = FastAPI()

app.include_router(orders.router)
app.include_router(customer.router)

@app.get("/")
def root():
    return {"message": "API is running"}
