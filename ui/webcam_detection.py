"""
Webcam Detection module – live object detection from camera feed.
"""

import time
import cv2
import streamlit as st

from ui.styles import inject_styles, section_header, metric_card
from core.detector import Detector


def render(detector: Detector):
    inject_styles()
    section_header("📹", "Webcam Detection", "Real-time object detection using your camera")

    if not detector.is_loaded:
        st.warning("⚠️ Model is not loaded. Please go to **Settings** and load a model first.")
        return

    st.info(
        "💡 **Tip:** Webcam detection runs in a loop. "
        "Press **Stop Detection** or refresh the page to end the session."
    )

    # Controls ────────────────────────────────────────────────────────
    col_start, col_stop = st.columns(2)
    with col_start:
        start = st.button("▶️ Start Detection", use_container_width=True, type="primary")
    with col_stop:
        stop = st.button("⏹️ Stop Detection", use_container_width=True)

    if stop:
        st.session_state["webcam_running"] = False

    if start:
        st.session_state["webcam_running"] = True

    # Live feed ───────────────────────────────────────────────────────
    if st.session_state.get("webcam_running", False):
        frame_display = st.empty()
        stats_row = st.columns(4)

        fps_placeholder = stats_row[0].empty()
        det_count_placeholder = stats_row[1].empty()
        elapsed_placeholder = stats_row[2].empty()
        total_placeholder = stats_row[3].empty()

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            st.error("❌ Could not access webcam. Please check your camera permissions.")
            st.session_state["webcam_running"] = False
            return

        frame_count = 0
        total_detections = 0
        session_start = time.time()

        try:
            while st.session_state.get("webcam_running", False):
                ret, frame = cap.read()
                if not ret:
                    st.warning("⚠️ Failed to read frame from webcam.")
                    break

                rendered, dets, elapsed = detector.detect_frame(frame)
                frame_count += 1
                total_detections += len(dets)

                # Display frame
                frame_rgb = cv2.cvtColor(rendered, cv2.COLOR_BGR2RGB)
                frame_display.image(frame_rgb, channels="RGB", use_container_width=True)

                # Stats
                fps = 1.0 / elapsed if elapsed > 0 else 0
                session_elapsed = time.time() - session_start

                fps_placeholder.markdown(
                    metric_card("FPS", f"{fps:.1f}"), unsafe_allow_html=True
                )
                det_count_placeholder.markdown(
                    metric_card("Current Objects", str(len(dets))),
                    unsafe_allow_html=True,
                )
                elapsed_placeholder.markdown(
                    metric_card("Session Time", f"{session_elapsed:.0f}s"),
                    unsafe_allow_html=True,
                )
                total_placeholder.markdown(
                    metric_card("Total Detections", str(total_detections)),
                    unsafe_allow_html=True,
                )
        finally:
            cap.release()
            st.session_state["webcam_running"] = False

        st.success(
            f"📹 Session ended. {frame_count} frames processed, "
            f"{total_detections} total detections."
        )
