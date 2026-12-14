"""Security event center backed by persisted audit records."""
import json
import streamlit as st
from utils.helpers import format_timestamp


def render(services, workspace_id: str) -> None:
    st.markdown('<div class="eyebrow">DEFENSE & AUDIT</div>', unsafe_allow_html=True)
    st.title("Security center")
    events = services.metadata_store.list_security_events(workspace_id, limit=200)
    counts = {severity: sum(1 for event in events if event["severity"] == severity) for severity in ("high", "medium", "low", "info")}
    cols = st.columns(4)
    from ui.styles import metric_card
    for col, severity in zip(cols, ("high", "medium", "low", "info")):
        with col:
            metric_card(f"{severity.upper()} EVENTS", counts[severity], "Persisted event records")
    st.write("")
    st.markdown("#### Recent activity")
    if not events:
        st.info("No security events have been recorded in this workspace yet.")
        return
    rows = []
    for event in events:
        detail = event["details"]
        summary = ", ".join(f"{key}: {value}" for key, value in detail.items())
        rows.append({
            "Time": format_timestamp(event["created_at"]),
            "Event": event["event_type"].replace("_", " ").title(),
            "Severity": event["severity"].upper(),
            "Details": summary[:240],
        })
    st.dataframe(rows, use_container_width=True, hide_index=True)
    with st.expander("View raw structured events"):
        st.code(json.dumps(events, indent=2, ensure_ascii=False), language="json")
    st.caption("Event metadata is allow-listed. Document contents, matched secret values and full user prompts are not written to security logs.")
