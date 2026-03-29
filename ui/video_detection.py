"""
Video Detection module – upload, process frame-by-frame, display results.
"""

import tempfile
import cv2
import streamlit as st
from datetime import datetime

from ui.styles import inject_styles, section_header, metric_card
from core.detector import Detector


def render(detector: Detector):
    inject_styles()
    section_header("🎬", "Video Detection", "Upload a video to process with YOLOv5 detection")

    if not detector.is_loaded:
        st.warning("⚠️ Model is not loaded. Please go to **Settings** and load a model first.")
        return

    uploaded = st.file_uploader(
        "Choose a video file",
        type=["mp4", "avi", "mov", "mkv"],
        key="vid_upload",
    )

    if uploaded is not None:
        # Write to temp file so OpenCV can read it ────────────────────
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
        tfile.write(uploaded.read())
        tfile.flush()

        cap = cv2.VideoCapture(tfile.name)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # Info row ────────────────────────────────────────────────────
        i1, i2, i3 = st.columns(3)
        with i1:
            st.markdown(metric_card("Total Frames", str(total_frames)), unsafe_allow_html=True)
        with i2:
            st.markdown(metric_card("Resolution", f"{width}×{height}"), unsafe_allow_html=True)
        with i3:
            st.markdown(metric_card("FPS", f"{fps:.1f}"), unsafe_allow_html=True)

        st.markdown("---")

        # Controls ────────────────────────────────────────────────────
        skip = st.slider("Process every N-th frame", min_value=1, max_value=10, value=3,
                          help="Higher = faster processing, lower quality")

        if st.button("▶️ Start Processing", use_container_width=True):
            progress_bar = st.progress(0, text="Processing video...")
            frame_display = st.empty()
            stats_area = st.empty()

            processed = 0
            total_detections = 0
            all_detections: list[dict] = []
            frame_idx = 0

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame_idx += 1
                if frame_idx % skip != 0:
                    continue

                rendered, dets, elapsed = detector.detect_frame(frame)
                processed += 1
                total_detections += len(dets)
                all_detections.extend(dets)

                # Show frame
                frame_rgb = cv2.cvtColor(rendered, cv2.COLOR_BGR2RGB)
                frame_display.image(frame_rgb, caption=f"Frame {frame_idx}/{total_frames}",
                                    use_container_width=True)

                # Update progress
                pct = min(frame_idx / total_frames, 1.0)
                progress_bar.progress(pct, text=f"Processing frame {frame_idx}/{total_frames}")

                # Live stats
                inf_fps = 1.0 / elapsed if elapsed > 0 else 0
                stats_area.markdown(
                    f"**Detections:** {total_detections} &nbsp;|&nbsp; "
                    f"**Inference FPS:** {inf_fps:.1f} &nbsp;|&nbsp; "
                    f"**Frames processed:** {processed}"
                )

            cap.release()
            progress_bar.progress(1.0, text="✅ Processing complete!")

            # Summary ─────────────────────────────────────────────────
            st.success(f"🎉 Finished! Processed {processed} frames, detected {total_detections} objects total.")

            summary = Detector.class_summary(all_detections)
            if summary:
                st.markdown("##### 📊 Class Summary")
                import plotly.express as px
                fig = px.pie(
                    names=list(summary.keys()),
                    values=list(summary.values()),
                    color_discrete_sequence=[
                        "#00D4AA", "#FFB347", "#FF6B6B", "#008B8B",
                        "#9370DB", "#1E90FF", "#FFD700", "#32CD32",
                    ],
                )
                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#FAFAFA",
                    margin=dict(l=20, r=20, t=30, b=20),
                    height=350,
                )
                st.plotly_chart(fig, use_container_width=True)

            # Save to history
            _save_history(uploaded.name, processed, total_detections, all_detections)


def _save_history(filename: str, frames: int, count: int, detections: list):
    if "history" not in st.session_state:
        st.session_state["history"] = []

    st.session_state["history"].append({
        "filename": filename,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "count": count,
        "frames_processed": frames,
        "time_ms": 0,
        "detections": detections,
        "type": "video",
    })
