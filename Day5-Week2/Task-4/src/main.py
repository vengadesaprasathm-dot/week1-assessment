from fastapi import (
    BackgroundTasks,
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Query,
    Request,
    Response,
    status
)
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.auth import require_api_key
from src.config import WEBHOOK_SECRET
from src.database import get_db
from src.models import Customer
from src.schemas import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
    CustomerList
)
from src.webhook import process_event, verify_signature

app = FastAPI(
    title="Day 5 Task 4 - Integrated Customer API"
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post(
    "/customers",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_api_key)]
)
def create_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(Customer).filter(
        Customer.email == str(payload.email)
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="A customer with this email already exists"
        )

    customer = Customer(
        name=payload.name,
        email=str(payload.email)
    )

    db.add(customer)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A customer with this email already exists"
        )

    db.refresh(customer)
    return customer


@app.get(
    "/customers",
    response_model=CustomerList,
    dependencies=[Depends(require_api_key)]
)
def list_customers(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    total = db.query(func.count(Customer.id)).scalar() or 0

    items = (
        db.query(Customer)
        .order_by(Customer.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "items": items,
        "page": page,
        "page_size": page_size,
        "total": total
    }


@app.get(
    "/customers/{customer_id}",
    response_model=CustomerResponse,
    dependencies=[Depends(require_api_key)]
)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer


@app.put(
    "/customers/{customer_id}",
    response_model=CustomerResponse,
    dependencies=[Depends(require_api_key)]
)
def update_customer(
    customer_id: int,
    payload: CustomerUpdate,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    duplicate = db.query(Customer).filter(
        Customer.email == str(payload.email),
        Customer.id != customer_id
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="A customer with this email already exists"
        )

    customer.name = payload.name
    customer.email = str(payload.email)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A customer with this email already exists"
        )

    db.refresh(customer)
    return customer


@app.delete(
    "/customers/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_api_key)]
)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    db.delete(customer)
    db.commit()

    return Response(status_code=204)


@app.post("/webhooks/customer-events")
async def receive_customer_event(
    request: Request,
    background_tasks: BackgroundTasks,
    x_signature: str | None = Header(
        default=None,
        alias="X-Signature"
    )
):
    raw_body = await request.body()

    if not x_signature:
        raise HTTPException(
            status_code=401,
            detail="Missing signature"
        )

    if not verify_signature(
        raw_body,
        x_signature,
        WEBHOOK_SECRET
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid signature"
        )

    background_tasks.add_task(process_event, raw_body)

    return {"status": "accepted"}