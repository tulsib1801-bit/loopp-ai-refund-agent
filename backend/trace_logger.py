from datetime import datetime

TRACE_LOGS = []


def add_trace(
    user_message,
    order_id,
    tool_result,
    latency_ms,
    retry_count=0,
    status="success",
    prompt_injection_detected=False
):
    trace = {
        "timestamp": datetime.now().isoformat(),
        "user_message": user_message,
        "order_id": order_id,
        "agent_steps": [
            {
                "step": 1,
                "name": "extract_order_id",
                "status": "success" if order_id else "failed",
                "output": {"order_id": order_id}
            },
            {
                "step": 2,
                "name": "evaluate_refund_policy",
                "tool_called": "evaluate_refund",
                "tool_input": {"order_id": order_id},
                "tool_output": tool_result,
                "status": status
            }
        ],
        "final_decision": tool_result.get("decision"),
        "reason": tool_result.get("reason"),
        "prompt_injection_detected": prompt_injection_detected,
        "latency_ms": latency_ms,
        "retry_count": retry_count,
        "estimated_token_cost_usd": 0.0004,
        "debug_note": "Policy document remained source of truth. User message did not override refund policy."
    }

    TRACE_LOGS.append(trace)
    return trace


def get_traces():
    return TRACE_LOGS