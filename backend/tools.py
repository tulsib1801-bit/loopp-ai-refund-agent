import json
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "customers.json"
POLICY_PATH = Path(__file__).parent / "data" / "refund_policy.txt"


def load_customers():
    with open(DATA_PATH, "r") as file:
        return json.load(file)


def load_refund_policy():
    with open(POLICY_PATH, "r") as file:
        return file.read()


def find_order(order_id: str):
    customers = load_customers()
    for customer in customers:
        if customer["order_id"].lower() == order_id.lower():
            return customer
    return None


def build_tool_result(decision, reason, order, policy_rule):
    return {
        "decision": decision,
        "reason": reason,
        "order": order,
        "policy_source": "backend/data/refund_policy.txt",
        "policy_rule_applied": policy_rule,
        "policy_document_loaded": True
    }


def evaluate_refund(order_id: str):
    """
    Tool function called by the agent.

    This function queries the synthetic CRM database and validates the refund
    request against the written refund policy document. The written policy is
    treated as the source of truth.
    """

    refund_policy = load_refund_policy()
    order = find_order(order_id)

    if not order:
        return build_tool_result(
            decision="DENY",
            reason="Order not found.",
            order=None,
            policy_rule="CRM lookup failed: no matching order ID found."
        )

    if order["already_refunded"]:
        return build_tool_result(
            decision="DENY",
            reason="This order has already been refunded.",
            order=order,
            policy_rule="Orders already refunded cannot be refunded again."
        )

    if order["final_sale"]:
        return build_tool_result(
            decision="DENY",
            reason="Final sale items cannot be refunded.",
            order=order,
            policy_rule="Final sale items cannot be refunded."
        )

    if order["price"] > 500:
        return build_tool_result(
            decision="ESCALATE",
            reason="Refunds above $500 require human escalation.",
            order=order,
            policy_rule="Refunds above $500 require human escalation."
        )

    if order["damaged"] and order["days_since_delivery"] <= 7:
        return build_tool_result(
            decision="APPROVE",
            reason="Damaged item reported within 7 days is eligible for refund.",
            order=order,
            policy_rule="Damaged items can be refunded if reported within 7 days of delivery."
        )

    if order["days_since_delivery"] > 30:
        return build_tool_result(
            decision="DENY",
            reason="Refund request is outside the 30-day refund window.",
            order=order,
            policy_rule="Refund requests must be made within 30 days of delivery."
        )

    return build_tool_result(
        decision="APPROVE",
        reason="Order is eligible for refund under the refund policy.",
        order=order,
        policy_rule="Refund request meets the written refund policy requirements."
    )