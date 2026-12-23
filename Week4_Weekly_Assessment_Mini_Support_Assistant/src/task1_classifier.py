import json
from pathlib import Path
from .config import ROOT, PROMPTS_DIR, DATA_DIR
from .llm import chat_json, chat_text

CATEGORIES = ("Billing", "Technical", "Account")

def _offline_classify(ticket: str) -> str:
    t = ticket.lower()
    billing = ["invoice", "charged", "charge", "payment", "refund", "subscription", "renew", "plan", "price", "billing", "card"]
    account = ["password", "sign in", "sign-in", "login", "log in", "locked out", "profile", "account", "user access", "email address"]
    if any(x in t for x in billing): return "Billing"
    if any(x in t for x in account): return "Account"
    return "Technical"

def classify_ticket(ticket: str, version: str = "v2") -> dict:
    if version not in {"v1", "v2"}:
        raise ValueError("version must be v1 or v2")
    prompt = (PROMPTS_DIR / f"classifier_{version}.txt").read_text(encoding="utf-8")
    if version == "v2":
        result = chat_json("Follow the provided ticket classification instructions exactly.", prompt.replace("{ticket}", ticket))
        category = (result or {}).get("category")
    else:
        answer = chat_text("Follow the provided ticket classification instructions exactly.", prompt.replace("{ticket}", ticket))
        category = (answer or "").strip()
    if category not in CATEGORIES:
        category = _offline_classify(ticket)
        mode = "offline"
    else:
        mode = "openai"
    return {"category": category, "mode": mode, "version": version}

def load_golden():
    path = DATA_DIR / "golden.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def run_eval(version: str = "v2") -> dict:
    rows = load_golden()
    results = [classify_ticket(row["ticket"], version) for row in rows]
    correct = sum(r["category"] == row["category"] for r,row in zip(results, rows))
    modes = sorted(set(r["mode"] for r in results))
    report = {"version": version, "correct": correct, "total": len(rows), "accuracy": round(correct/len(rows), 4), "mode": modes, "results": [
        {"ticket": row["ticket"], "expected": row["category"], "predicted": result["category"], "correct": row["category"] == result["category"]}
        for row,result in zip(rows,results)
    ]}
    (ROOT/"outputs"/f"eval_{version}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
