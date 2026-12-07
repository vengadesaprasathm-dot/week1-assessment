"""Insert five order events and aggregate order totals by customer in MongoDB."""
import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

EVENTS = [
    {"event_id": "e1", "customer_id": 1, "amount": 700},
    {"event_id": "e2", "customer_id": 1, "amount": 600},
    {"event_id": "e3", "customer_id": 2, "amount": 300},
    {"event_id": "e4", "customer_id": 2, "amount": 200},
    {"event_id": "e5", "customer_id": 3, "amount": 450},
]


def main():
    client = MongoClient(os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017"))
    collection = client[os.getenv("MONGODB_DATABASE", "retail_analytics")]["order_events"]
    collection.delete_many({"event_id": {"$in": [e["event_id"] for e in EVENTS]}})
    collection.insert_many(EVENTS)
    pipeline = [
        {"$group": {"_id": "$customer_id", "total": {"$sum": "$amount"}}},
        {"$sort": {"_id": 1}},
    ]
    for row in collection.aggregate(pipeline):
        print(f"Mongo totals: customer {row['_id']} -> {row['total']}")
    client.close()


if __name__ == "__main__":
    main()
