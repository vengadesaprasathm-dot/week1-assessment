import sqlite3
from pathlib import Path
from .config import ROOT
from .llm import get_client
from .config import MODEL

CUSTOMERS = {
    "1": {"customer_id":"1", "name":"Ravi Kumar", "plan":"Basic", "status":"Active"},
    "2": {"customer_id":"2", "name":"Meena Shah", "plan":"Premium", "status":"Active"},
    "3": {"customer_id":"3", "name":"Arun Das", "plan":"Starter", "status":"Suspended"},
}
DB_PATH = ROOT / "outputs" / "orders.db"

def init_orders_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.execute("CREATE TABLE IF NOT EXISTS orders (order_id TEXT PRIMARY KEY, customer_id TEXT, status TEXT)")
        con.executemany("INSERT OR REPLACE INTO orders VALUES (?, ?, ?)", [
            ("1042","2","Out for delivery"), ("1043","1","Processing"), ("1044","3","Delivered")
        ])

def get_customer(customer_id: str) -> dict:
    return CUSTOMERS.get(str(customer_id), {"error": f"Customer {customer_id} not found"})

def get_order_status(order_id: str) -> dict:
    init_orders_db()
    with sqlite3.connect(DB_PATH) as con:
        row = con.execute("SELECT order_id, customer_id, status FROM orders WHERE order_id=?", (str(order_id),)).fetchone()
    return {"order_id":row[0], "customer_id":row[1], "status":row[2]} if row else {"error":f"Order {order_id} not found"}

def dispatch_tool(name: str, arguments: dict) -> dict:
    if name == "get_customer":
        return get_customer(str(arguments.get("customer_id", "")))
    if name == "get_order_status":
        return get_order_status(str(arguments.get("order_id", "")))
    return {"error": f"Unknown tool: {name}"}

def answer_tool_question(message: str) -> dict:
    # In online mode, let the model select from the two allow-listed function tools.
    client = get_client()
    if client is not None:
        tool_specs = [
            {"type":"function","function":{"name":"get_customer","description":"Look up a customer in the mock CRM by customer ID.","parameters":{"type":"object","properties":{"customer_id":{"type":"string"}},"required":["customer_id"],"additionalProperties":False}}},
            {"type":"function","function":{"name":"get_order_status","description":"Look up an order status by order ID.","parameters":{"type":"object","properties":{"order_id":{"type":"string"}},"required":["order_id"],"additionalProperties":False}}},
        ]
        try:
            first = client.chat.completions.create(
                model=MODEL, temperature=0,
                messages=[{"role":"system","content":"You are a support assistant. Use the provided tools whenever the user asks for customer or order information. You may call both tools for one request. Never invent tool results."},
                          {"role":"user","content":message}],
                tools=tool_specs, tool_choice="auto",
            )
            msg = first.choices[0].message
            if msg.tool_calls:
                tool_results=[]
                followup=[{"role":"user","content":message},{"role":"assistant","content":msg.content or "", "tool_calls":[tc.model_dump() for tc in msg.tool_calls]}]
                for tc in msg.tool_calls:
                    import json
                    args=json.loads(tc.function.arguments or "{}")
                    result=dispatch_tool(tc.function.name,args)
                    tool_results.append({"tool":tc.function.name,"result":result})
                    followup.append({"role":"tool","tool_call_id":tc.id,"content":json.dumps(result)})
                final=client.chat.completions.create(
                    model=MODEL, temperature=0,
                    messages=[{"role":"system","content":"Summarize only the supplied tool results. If a lookup failed, state that clearly."}]+followup,
                )
                return {"answer":final.choices[0].message.content or "", "tool_calls":tool_results, "mode":"openai"}
        except Exception:
            # Fall back to the deterministic allow-listed dispatcher on API/tool errors.
            pass

    # Offline deterministic tool selection.
    import re
    calls=[]
    customer = re.search(r"customer\s*(?:id\s*)?(\d+)", message, re.I)
    order = re.search(r"order\s*(?:#|id\s*)?(\d+)", message, re.I)
    if customer: calls.append({"tool":"get_customer","result":dispatch_tool("get_customer", {"customer_id":customer.group(1)})})
    if order: calls.append({"tool":"get_order_status","result":dispatch_tool("get_order_status", {"order_id":order.group(1)})})
    if not calls:
        return {"answer":"I can look up a customer by customer ID or an order by order ID. Please include the relevant ID.", "tool_calls":[], "mode":"offline"}
    bits=[]
    for call in calls:
        result=call["result"]
        if "plan" in result: bits.append(f"Customer {result['customer_id']} ({result['name']}) is on the {result['plan']} plan.")
        elif "status" in result: bits.append(f"Order {result['order_id']} is {result['status'].lower()}.")
        else: bits.append(result["error"] + ".")
    return {"answer":" ".join(bits), "tool_calls":calls, "mode":"offline"}
