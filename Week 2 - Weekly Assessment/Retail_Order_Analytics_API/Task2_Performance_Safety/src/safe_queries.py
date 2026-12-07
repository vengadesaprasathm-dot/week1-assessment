"""Demonstrate parameterized SQL. The input is always treated as data, not SQL."""
import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor

load_dotenv()


def get_orders(customer_id):
    """Return orders for an exact customer_id using a bound parameter."""
    conn = psycopg2.connect(os.environ["DATABASE_URL"].replace(
        "postgresql+psycopg2://", "postgresql://"
    ))
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Comparing the integer column as text lets the malicious string
            # be safely compared as a value and return zero rows.
            cur.execute(
                "SELECT id, customer_id, amount, ordered_at "
                "FROM orders WHERE customer_id::text = %s ORDER BY id",
                (str(customer_id),),
            )
            return cur.fetchall()
    finally:
        conn.close()


if __name__ == "__main__":
    print("Normal input customer 1:")
    print(get_orders("1"))
    print("\nInjection-style input '1 OR 1=1':")
    result = get_orders("1 OR 1=1")
    print(result)
    print(f"Rows returned: {len(result)}")
