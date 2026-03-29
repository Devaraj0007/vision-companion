"""
Dashboard page – landing view for Vision Companion.
"""

import streamlit as st
from ui.styles import inject_styles, metric_card, feature_card, status_badge, section_header


def render(detector):
    inject_styles()

    # ── Hero ────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div style="text-align:center; padding: 2rem 0 0.5rem;">
            <h1 style="font-size:2.6rem; font-weight:800; margin-bottom:0.2rem;
                        background: linear-gradient(135deg, #00D4AA, #008B8B);
                        -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                Vision Companion
            </h1>
            <p style="color:#8B8FA3; font-size:1.05rem; margin-top:0;">
                Object Detection System &nbsp;·&nbsp; Powered by YOLOv5
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ── Model status row ────────────────────────────────────────────────
    section_header("📊", "System Overview")

    c1, c2, c3 = st.columns(3)
    with c1:
        badge = status_badge(detector.is_loaded)
        model_name = detector.model_name if detector.is_loaded else "—"
        st.markdown(
            metric_card("Model Status", badge, f"Active model: {model_name}"),
            unsafe_allow_html=True,
        )
    with c2:
        device_label = detector.device.upper() if detector.is_loaded else "—"
        st.markdown(
            metric_card("Device", device_label, "Inference hardware"),
            unsafe_allow_html=True,
        )
    with c3:
        conf = f"{detector.conf_threshold * 100:.0f}%"
        st.markdown(
            metric_card("Confidence", conf, f"IoU: {detector.iou_threshold}"),
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Feature cards ───────────────────────────────────────────────────
    section_header("🚀", "Quick Actions", "Select a module to get started")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            feature_card("🖼️", "Image Detection",
                         "Upload an image and detect objects with bounding boxes and confidence scores."),
            unsafe_allow_html=True,
        )
        if st.button("Open Image Detection", key="dash_img", use_container_width=True):
            st.session_state["nav"] = "🖼️ Image Detection"
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown(
            feature_card("📹", "Webcam Detection",
                         "Real-time object detection using your webcam with live FPS counter."),
            unsafe_allow_html=True,
        )
        if st.button("Open Webcam Detection", key="dash_cam", use_container_width=True):
            st.session_state["nav"] = "📹 Webcam Detection"
            st.rerun()

    with col2:
        st.markdown(
            feature_card("🎬", "Video Detection",
                         "Process video files frame-by-frame and visualize detection results."),
            unsafe_allow_html=True,
        )
        if st.button("Open Video Detection", key="dash_vid", use_container_width=True):
            st.session_state["nav"] = "🎬 Video Detection"
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown(
            feature_card("📋", "Detection History",
                         "Browse previous detection results, re-open and compare outputs."),
            unsafe_allow_html=True,
        )
        if st.button("Open History", key="dash_hist", use_container_width=True):
            st.session_state["nav"] = "📋 History"
            st.rerun()
