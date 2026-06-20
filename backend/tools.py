import json
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "customers.json"


def load_customers():
    with open(DATA_PATH, "r") as file:
        return json.load(file)


def find_order(order_id: str):
    customers = load_customers()
    for customer in customers:
        if customer["order_id"].lower() == order_id.lower():
            return customer
    return None


def evaluate_refund(order_id: str):
    order = find_order(order_id)

    if not order:
        return {
            "decision": "DENY",
            "reason": "Order not found.",
            "order": None
        }

    if order["already_refunded"]:
        return {
            "decision": "DENY",
            "reason": "This order has already been refunded.",
            "order": order
        }

    if order["final_sale"]:
        return {
            "decision": "DENY",
            "reason": "Final sale items cannot be refunded.",
            "order": order
        }

    if order["price"] > 500:
        return {
            "decision": "ESCALATE",
            "reason": "Refunds above $500 require human escalation.",
            "order": order
        }

    if order["damaged"] and order["days_since_delivery"] <= 7:
        return {
            "decision": "APPROVE",
            "reason": "Damaged item reported within 7 days is eligible for refund.",
            "order": order
        }

    if order["days_since_delivery"] > 30:
        return {
            "decision": "DENY",
            "reason": "Refund request is outside the 30-day refund window.",
            "order": order
        }

    return {
        "decision": "APPROVE",
        "reason": "Order is eligible for refund under the refund policy.",
        "order": order
    }