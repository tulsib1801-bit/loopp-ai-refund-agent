import os
import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Loopp AI Refund Agent", layout="wide")

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.title("🤖 Loopp AI Refund Agent")
st.caption("AI Customer Support Agent for e-commerce refund approval, denial, and escalation.")

tab1, tab2 = st.tabs(["Customer Chat", "Admin Dashboard"])

with tab1:
    st.subheader("Customer Support Chat")

    st.info(f"Backend API: {API_BASE_URL}")

    user_message = st.text_input(
        "Enter your refund request",
        placeholder="Example: I want a refund for order O1001"
    )

    if st.button("Submit Request"):
        if not user_message.strip():
            st.warning("Please enter a refund request.")
        else:
            try:
                response = requests.post(
                    f"{API_BASE_URL}/chat",
                    json={"message": user_message},
                    timeout=15
                )

                response.raise_for_status()
                result = response.json()

                st.success(result["response"])

            except Exception as e:
                st.error(f"Backend connection error: {e}")

with tab2:
    st.subheader("Agent Trace Logs")

    try:
        response = requests.get(f"{API_BASE_URL}/traces", timeout=15)
        response.raise_for_status()
        traces = response.json()

        if traces:
            summary_rows = []
            for trace in traces:
                summary_rows.append({
                    "timestamp": trace.get("timestamp"),
                    "order_id": trace.get("order_id"),
                    "decision": trace.get("final_decision"),
                    "reason": trace.get("reason"),
                    "latency_ms": trace.get("latency_ms"),
                    "retry_count": trace.get("retry_count"),
                    "prompt_injection": trace.get("prompt_injection_detected"),
                    "estimated_tokens": trace.get("estimated_tokens"),
                    "estimated_token_cost_usd": trace.get("estimated_token_cost_usd")
                })

            st.write("### Trace Summary")
            st.dataframe(pd.DataFrame(summary_rows), use_container_width=True)

            st.write("### Full Raw Trace")
            st.json(traces)
        else:
            st.info("No traces yet.")

    except Exception as e:
        st.error(f"Cannot load traces from backend: {e}")