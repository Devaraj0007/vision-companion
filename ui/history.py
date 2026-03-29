"""
Detection History panel – browse and re-open past detection results.
"""

import streamlit as st
import plotly.express as px

from ui.styles import inject_styles, section_header
from core.detector import Detector


def render(detector: Detector):
    inject_styles()
    section_header("📋", "Detection History", "Browse your previous detection results")

    history: list[dict] = st.session_state.get("history", [])

    if not history:
        st.info("📭 No detection history yet. Run some detections first!")
        return

    # Summary metrics ─────────────────────────────────────────────────
    total_runs = len(history)
    total_objects = sum(h["count"] for h in history)
    types = {h["type"] for h in history}

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Runs", total_runs)
    c2.metric("Total Objects Detected", total_objects)
    c3.metric("Input Types Used", ", ".join(types).title())

    st.markdown("---")

    # History entries ─────────────────────────────────────────────────
    for idx, entry in enumerate(reversed(history)):
        i = total_runs - 1 - idx  # original index

        type_icon = {"image": "🖼️", "video": "🎬", "webcam": "📹"}.get(entry["type"], "📄")
        det_names = ", ".join(set(d["class"] for d in entry["detections"][:8])) if entry["detections"] else "None"

        with st.expander(
            f'{type_icon}  **{entry["filename"]}**  ·  {entry["timestamp"]}  '
            f'·  {entry["count"]} objects',
            expanded=(idx == 0),
        ):
            mc1, mc2 = st.columns(2)
            mc1.markdown(f"**Type:** {entry['type'].title()}")
            mc1.markdown(f"**Date:** {entry['timestamp']}")
            mc2.markdown(f"**Objects detected:** {entry['count']}")
            if entry.get("time_ms"):
                mc2.markdown(f"**Processing time:** {entry['time_ms']} ms")
            if entry.get("frames_processed"):
                mc2.markdown(f"**Frames processed:** {entry['frames_processed']}")

            # Detection list
            if entry["detections"]:
                st.markdown("**Detected classes:** " + det_names)

                # Confidence distribution
                confidences = [d["confidence"] for d in entry["detections"]]
                if len(confidences) > 1:
                    fig = px.histogram(
                        x=confidences,
                        nbins=20,
                        labels={"x": "Confidence (%)", "y": "Count"},
                        color_discrete_sequence=["#00D4AA"],
                    )
                    fig.update_layout(
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                        font_color="#FAFAFA",
                        xaxis=dict(showgrid=False),
                        yaxis=dict(showgrid=True, gridcolor="#2D2D4A"),
                        margin=dict(l=20, r=20, t=10, b=20),
                        height=220,
                        showlegend=False,
                    )
                    st.plotly_chart(fig, use_container_width=True, key=f"hist_chart_{i}")

    # Clear history button ────────────────────────────────────────────
    st.markdown("---")
    if st.button("🗑️ Clear All History", use_container_width=True):
        st.session_state["history"] = []
        st.rerun()
