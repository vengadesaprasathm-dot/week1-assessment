"""Atomic order placement demonstration."""
from sqlalchemy import select, update
from .database import SessionLocal
from .models import Customer, Product, Order


def place_order(customer_id: int, product_id: int, qty: int, force_error: bool = False):
    if qty <= 0:
        raise ValueError("qty must be greater than zero")
    with SessionLocal() as session:
        try:
            with session.begin():
                customer = session.get(Customer, customer_id)
                product = session.execute(
                    select(Product).where(Product.id == product_id).with_for_update()
                ).scalar_one_or_none()
                if customer is None:
                    raise ValueError("Customer not found")
                if product is None:
                    raise ValueError("Product not found")
                if product.stock < qty:
                    raise ValueError("Insufficient stock")
                old_stock = product.stock
                product.stock -= qty
                session.flush()
                if force_error:
                    raise RuntimeError("Forced error after stock update")
                order = Order(
                    customer_id=customer_id,
                    product_id=product_id,
                    qty=qty,
                    total_amount=product.price * qty,
                )
                session.add(order)
                session.flush()
                return order.id, old_stock, product.stock
        except Exception:
            session.rollback()
            raise


def demo():
    with SessionLocal() as session:
        # Use a separate demonstration product so this script does not alter Task 1 data.
        customer = session.get(Customer, 1)
        if customer is None:
            customer = Customer(id=1, name="Arun", city="Chennai", phone=None)
            session.add(customer)
        product = session.get(Product, 9001)
        if product is None:
            product = Product(id=9001, name="Demo Laptop", stock=10, price=650)
            session.add(product)
        session.commit()

    order_id, before, after = place_order(1, 9001, 2)
    print(f"Order placed: stock {before} -> {after} (order id {order_id})")

    with SessionLocal() as session:
        product = session.get(Product, 9001)
        product.stock = 10
        session.commit()

    try:
        place_order(1, 9001, 2, force_error=True)
    except RuntimeError as exc:
        with SessionLocal() as session:
            stock = session.get(Product, 9001).stock
        print(f"Forced failure: rolled back, stock still {stock} ({exc})")


if __name__ == "__main__":
    demo()
