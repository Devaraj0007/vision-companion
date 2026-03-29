"""
Image Detection module – upload, detect, and download results.
"""

import io
import cv2
import numpy as np
import streamlit as st
import plotly.express as px
from datetime import datetime
from PIL import Image

from ui.styles import inject_styles, section_header, metric_card
from core.detector import Detector


def render(detector: Detector):
    inject_styles()
    section_header("🖼️", "Image Detection", "Upload an image to run YOLOv5 object detection")

    if not detector.is_loaded:
        st.warning("⚠️ Model is not loaded. Please go to **Settings** and load a model first.")
        return

    uploaded = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png", "bmp", "webp"],
        key="img_upload",
    )

    if uploaded is not None:
        # Decode image ────────────────────────────────────────────────
        file_bytes = np.asarray(bytearray(uploaded.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        col_orig, col_result = st.columns(2)
        with col_orig:
            st.markdown("##### 📤 Uploaded Image")
            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_container_width=True)

        # Run detection ───────────────────────────────────────────────
        with st.spinner("🔍 Running detection..."):
            result = detector.detect_image(image)

        if "error" in result:
            st.error(result["error"])
            return

        with col_result:
            st.markdown("##### ✅ Detection Result")
            result_rgb = cv2.cvtColor(result["image"], cv2.COLOR_BGR2RGB)
            st.image(result_rgb, use_container_width=True)

        st.markdown("---")

        # Stats row ───────────────────────────────────────────────────
        s1, s2, s3 = st.columns(3)
        with s1:
            st.markdown(
                metric_card("Objects Detected", str(result["count"])),
                unsafe_allow_html=True,
            )
        with s2:
            st.markdown(
                metric_card("Processing Time", f'{result["time_ms"]} ms'),
                unsafe_allow_html=True,
            )
        with s3:
            if result["detections"]:
                avg_conf = sum(d["confidence"] for d in result["detections"]) / len(result["detections"])
                st.markdown(
                    metric_card("Avg Confidence", f"{avg_conf:.1f}%"),
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(metric_card("Avg Confidence", "—"), unsafe_allow_html=True)

        # Detections table ────────────────────────────────────────────
        if result["detections"]:
            st.markdown("##### 🏷️ Detected Objects")
            for det in result["detections"]:
                conf_color = "#00D4AA" if det["confidence"] >= 70 else "#FFB347" if det["confidence"] >= 40 else "#FF6B6B"
                st.markdown(
                    f"""
                    <div class="detection-result" style="display:flex; justify-content:space-between; align-items:center;">
                        <span class="det-class">{det["class"]}</span>
                        <span style="color:{conf_color}; font-weight:600;">{det["confidence"]:.1f}%</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Class summary chart ─────────────────────────────────────
            summary = Detector.class_summary(result["detections"])
            if summary:
                st.markdown("##### 📊 Class Summary")
                fig = px.bar(
                    x=list(summary.keys()),
                    y=list(summary.values()),
                    labels={"x": "Class", "y": "Count"},
                    color_discrete_sequence=["#00D4AA"],
                )
                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#FAFAFA",
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor="#2D2D4A"),
                    margin=dict(l=20, r=20, t=30, b=20),
                    height=300,
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No objects detected in this image.")

        # Download button ─────────────────────────────────────────────
        result_pil = Image.fromarray(result_rgb)
        buf = io.BytesIO()
        result_pil.save(buf, format="PNG")
        st.download_button(
            "⬇️ Download Result Image",
            data=buf.getvalue(),
            file_name="detection_result.png",
            mime="image/png",
            use_container_width=True,
        )

        # Save to history ─────────────────────────────────────────────
        _save_history(uploaded.name, result)


def _save_history(filename: str, result: dict):
    """Append detection to session history."""
    if "history" not in st.session_state:
        st.session_state["history"] = []

    st.session_state["history"].append({
        "filename": filename,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "count": result["count"],
        "time_ms": result["time_ms"],
        "detections": result["detections"],
        "type": "image",
    })
