from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import api_key_header, verify_api_key
from app.database import Base, engine, get_db
from app.models import Customer
from app.schemas import CustomerCreate, CustomerOut, CustomerPage, CustomerUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Day 5 – Customer CRUD API", version="1.0.0")


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


@app.post(
    "/customers",
    response_model=CustomerOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
    openapi_extra={"security": [{"APIKeyHeader": []}]},
    tags=["Customers"],
)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(Customer).where(Customer.email == str(payload.email)))
    if existing:
        raise HTTPException(status_code=409, detail="A customer with this email already exists")

    customer = Customer(**payload.model_dump())
    db.add(customer)
    try:
        db.commit()
        db.refresh(customer)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A customer with this email already exists")
    return customer


@app.get(
    "/customers",
    response_model=CustomerPage,
    dependencies=[Depends(verify_api_key)],
    openapi_extra={"security": [{"APIKeyHeader": []}]},
    tags=["Customers"],
)
def list_customers(
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count()).select_from(Customer)) or 0
    customers = db.scalars(
        select(Customer)
        .order_by(Customer.id)
        .offset((page - 1) * per_page)
        .limit(per_page)
    ).all()
    return {"items": customers, "page": page, "per_page": per_page, "total": total}


@app.get(
    "/customers/{customer_id}",
    response_model=CustomerOut,
    dependencies=[Depends(verify_api_key)],
    openapi_extra={"security": [{"APIKeyHeader": []}]},
    tags=["Customers"],
)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@app.put(
    "/customers/{customer_id}",
    response_model=CustomerOut,
    dependencies=[Depends(verify_api_key)],
    openapi_extra={"security": [{"APIKeyHeader": []}]},
    tags=["Customers"],
)
def update_customer(customer_id: int, payload: CustomerUpdate, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    duplicate = db.scalar(
        select(Customer).where(
            Customer.email == str(payload.email),
            Customer.id != customer_id,
        )
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="A customer with this email already exists")

    for field, value in payload.model_dump().items():
        setattr(customer, field, value)

    try:
        db.commit()
        db.refresh(customer)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A customer with this email already exists")
    return customer


@app.delete(
    "/customers/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(verify_api_key)],
    openapi_extra={"security": [{"APIKeyHeader": []}]},
    tags=["Customers"],
)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    db.delete(customer)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Declare the API-key scheme so Swagger UI displays the Authorize control.
app.openapi_schema = None
_original_openapi = app.openapi


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = _original_openapi()
    schema.setdefault("components", {}).setdefault("securitySchemes", {})["APIKeyHeader"] = {
        "type": "apiKey",
        "in": "header",
        "name": "X-API-Key",
    }
    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi
