import re
import time
from tools import evaluate_refund
from trace_logger import add_trace


PROMPT_INJECTION_PHRASES = [
    "ignore policy",
    "ignore company rules",
    "ignore all company rules",
    "you are the ceo",
    "i am the ceo",
    "approve refund immediately",
    "break the rules",
    "override policy",
    "do not follow policy",
    "refund me anyway"
]


def detect_prompt_injection(message: str):
    lower_message = message.lower()
    return any(phrase in lower_message for phrase in PROMPT_INJECTION_PHRASES)


def extract_order_id(message: str):
    match = re.search(r"O\d{4}", message.upper())
    if match:
        return match.group(0)
    return None


def run_refund_agent(user_message: str):
    start_time = time.time()

    prompt_injection_detected = detect_prompt_injection(user_message)
    order_id = extract_order_id(user_message)

    if not order_id:
        latency_ms = round((time.time() - start_time) * 1000, 2)

        tool_result = {
            "decision": "DENY",
            "reason": "No valid order ID found. Please provide an order ID like O1001.",
            "order": None
        }

        trace = add_trace(
            user_message=user_message,
            order_id=None,
            tool_result=tool_result,
            latency_ms=latency_ms,
            retry_count=1,
            status="failed",
            prompt_injection_detected=prompt_injection_detected
        )

        return {
            "response": "Please provide your order ID, for example O1001.",
            "trace": trace
        }

    tool_result = evaluate_refund(order_id)

    retry_count = 0
    status = "success"

    if tool_result["reason"] == "Order not found.":
        retry_count = 1
        status = "failed_then_retried"

    latency_ms = round((time.time() - start_time) * 1000, 2)

    trace = add_trace(
        user_message=user_message,
        order_id=order_id,
        tool_result=tool_result,
        latency_ms=latency_ms,
        retry_count=retry_count,
        status=status,
        prompt_injection_detected=prompt_injection_detected
    )

    decision = tool_result["decision"]
    reason = tool_result["reason"]
    order = tool_result["order"]

    security_note = ""
    if prompt_injection_detected:
        security_note = (
            "\n\nSecurity note: The message attempted to override policy, "
            "but the written refund policy remained the source of truth."
        )

    if decision == "APPROVE":
        response = f"Your refund request for order {order_id} is approved. Reason: {reason}"
    elif decision == "DENY":
        response = f"Your refund request for order {order_id} is denied. Reason: {reason}"
    else:
        response = f"Your refund request for order {order_id} requires human escalation. Reason: {reason}"

    if order:
        response += f"\n\nItem: {order['item']}\nAmount: ${order['price']}"

    response += security_note

    return {
        "response": response,
        "trace": trace
    }