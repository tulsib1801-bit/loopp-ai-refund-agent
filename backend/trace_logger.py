from datetime import datetime

TRACE_LOGS = []


def estimate_token_usage(user_message, tool_result, retry_count):
    """
    Estimated token/cost calculator for demo observability.

    This is not an actual OpenAI billing number because this local demo
    does not call a paid LLM API. It estimates cost based on message size,
    tool output size, agent steps, and retries.
    """
    message_tokens = max(20, len(user_message.split()) * 2)
    tool_output_tokens = max(40, len(str(tool_result).split()) * 2)
    agent_step_tokens = 60
    retry_tokens = retry_count * 75

    estimated_total_tokens = (
        message_tokens
        + tool_output_tokens
        + agent_step_tokens
        + retry_tokens
    )

    estimated_cost_per_1000_tokens = 0.005
    estimated_cost = (estimated_total_tokens / 1000) * estimated_cost_per_1000_tokens

    return {
        "estimated_tokens": estimated_total_tokens,
        "estimated_token_cost_usd": round(estimated_cost, 6)
    }


def add_trace(
    user_message,
    order_id,
    tool_result,
    latency_ms,
    retry_count=0,
    status="success",
    prompt_injection_detected=False
):
    token_usage = estimate_token_usage(
        user_message=user_message,
        tool_result=tool_result,
        retry_count=retry_count
    )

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
        "estimated_tokens": token_usage["estimated_tokens"],
        "estimated_token_cost_usd": token_usage["estimated_token_cost_usd"],
        "debug_note": "Policy document remained source of truth. User message did not override refund policy."
    }

    TRACE_LOGS.append(trace)
    return trace


def get_traces():
    return TRACE_LOGS