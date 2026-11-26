"""Task 2: CSV/JSON processing and safe REST API access."""
import csv
import json
import os
from pathlib import Path
import requests
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
OUTPUT = BASE / "output"
OUTPUT.mkdir(exist_ok=True)

def convert_employee_files():
    with (DATA / "employees.csv").open(newline="", encoding="utf-8") as file:
        employees = list(csv.DictReader(file))
    for employee in employees:
        employee["id"] = int(employee["id"])
        employee["salary"] = int(employee["salary"])
    with (OUTPUT / "employees.json").open("w", encoding="utf-8") as file:
        json.dump(employees, file, indent=2)
    high_earners = [row for row in employees if row["salary"] > 50000]
    with (OUTPUT / "high_earners.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=employees[0].keys())
        writer.writeheader()
        writer.writerows(high_earners)
    print(f"Rows read: {len(employees)} | High earners: {len(high_earners)}")

def fetch_users():
    load_dotenv(BASE / ".env")
    api_key = os.getenv("API_KEY")
    # The public JSONPlaceholder endpoint does not require an API key.
    headers = {"X-API-Key": api_key} if api_key else {}
    try:
        response = requests.get(
            "https://jsonplaceholder.typicode.com/users",
            headers=headers, timeout=5
        )
        response.raise_for_status()
        users = response.json()
        for user in users[:3]:
            print(f"{user['id']} - {user['name']} - {user['email']}")
        parsed = [{
            "id": user.get("id"),
            "name": user.get("name"),
            "city": user.get("address", {}).get("city"),
            "company": user.get("company", {}).get("name")
        } for user in users]
        with (OUTPUT / "users.json").open("w", encoding="utf-8") as file:
            json.dump(parsed, file, indent=2)
    except requests.exceptions.Timeout:
        print("Request timed out.")
    except requests.exceptions.ConnectionError:
        print("Connection error: unable to reach the API.")
    except requests.exceptions.HTTPError as error:
        print(f"HTTP error: {error}")

    try:
        missing = requests.get(
            "https://jsonplaceholder.typicode.com/users/9999", timeout=5
        )
        if missing.status_code == 404:
            print("/users/9999 -> 404 Not found")
        else:
            missing.raise_for_status()
    except requests.exceptions.Timeout:
        print("404 check timed out.")
    except requests.exceptions.ConnectionError:
        print("404 check connection error.")

if __name__ == "__main__":
    convert_employee_files()
    fetch_users()
