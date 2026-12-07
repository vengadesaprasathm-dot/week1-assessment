from fastapi import FastAPI, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from .database import get_db
from .models import Customer
from .schemas import CustomerCreate, CustomerUpdate, CustomerOut
from .auth import require_api_key
from .webhook import router as webhook_router

app = FastAPI(title="Retail Customer API", version="1.0.0")
app.include_router(webhook_router)


@app.post("/customers", response_model=CustomerOut, status_code=status.HTTP_201_CREATED,
          dependencies=[Depends(require_api_key)])
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    customer = Customer(**payload.model_dump())
    db.add(customer)
    try:
        db.commit()
        db.refresh(customer)
        return customer
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Customer email already exists")


@app.get("/customers", response_model=list[CustomerOut],
         dependencies=[Depends(require_api_key)])
def list_customers(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100),
                   db: Session = Depends(get_db)):
    offset = (page - 1) * per_page
    return db.scalars(select(Customer).order_by(Customer.id).offset(offset).limit(per_page)).all()


@app.get("/customers/{customer_id}", response_model=CustomerOut,
         dependencies=[Depends(require_api_key)])
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@app.put("/customers/{customer_id}", response_model=CustomerOut,
         dependencies=[Depends(require_api_key)])
def update_customer(customer_id: int, payload: CustomerUpdate, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    for key, value in payload.model_dump().items():
        setattr(customer, key, value)
    try:
        db.commit()
        db.refresh(customer)
        return customer
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Customer email already exists")


@app.delete("/customers/{customer_id}", status_code=status.HTTP_204_NO_CONTENT,
            dependencies=[Depends(require_api_key)])
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    db.delete(customer)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
