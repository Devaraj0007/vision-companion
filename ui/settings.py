"""
Settings panel – model selection, thresholds, device toggle.
"""

import torch
import streamlit as st

from ui.styles import inject_styles, section_header, metric_card, status_badge
from core.detector import Detector


def render(detector: Detector):
    inject_styles()
    section_header("⚙️", "Settings", "Configure model, thresholds, and hardware")

    # ── Current status ──────────────────────────────────────────────
    st.markdown("##### 📡 Current Status")
    sc1, sc2 = st.columns(2)
    with sc1:
        badge = status_badge(detector.is_loaded)
        model_name = detector.model_name if detector.is_loaded else "None"
        st.markdown(
            metric_card("Model", badge, f"Active: {model_name}"),
            unsafe_allow_html=True,
        )
    with sc2:
        st.markdown(
            metric_card("Device", detector.device.upper(), "Inference hardware"),
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Model selection ─────────────────────────────────────────────
    st.markdown("##### 🧠 Model Configuration")

    model_options = ["yolov5s", "yolov5m", "yolov5l"]
    current_idx = model_options.index(detector.model_name) if detector.model_name in model_options else 0

    selected_model = st.selectbox(
        "Select YOLOv5 Model",
        options=model_options,
        index=current_idx,
        help="Smaller models (s) are faster, larger models (l) are more accurate.",
    )

    model_info = {
        "yolov5s": ("Small – Fastest inference, good for real-time", "~14 MB"),
        "yolov5m": ("Medium – Balanced speed and accuracy", "~41 MB"),
        "yolov5l": ("Large – Highest accuracy, slower inference", "~89 MB"),
    }
    info_text, size = model_info[selected_model]
    st.caption(f"ℹ️ {info_text} · Size: {size}")

    # ── Device toggle ───────────────────────────────────────────────
    st.markdown("##### 💻 Hardware")
    gpu_available = torch.cuda.is_available()

    if gpu_available:
        device = st.radio(
            "Inference Device",
            options=["CPU", "GPU (CUDA)"],
            index=1 if detector.device == "cuda" else 0,
            horizontal=True,
        )
        device_str = "cuda" if device == "GPU (CUDA)" else "cpu"
    else:
        st.info("ℹ️ CUDA GPU not available. Running on CPU.")
        device_str = "cpu"

    st.markdown("---")

    # ── Thresholds ──────────────────────────────────────────────────
    st.markdown("##### 🎯 Detection Thresholds")

    conf = st.slider(
        "Confidence Threshold",
        min_value=0.05,
        max_value=1.0,
        value=detector.conf_threshold,
        step=0.05,
        help="Minimum confidence score to consider a detection valid.",
    )

    iou = st.slider(
        "IoU Threshold (NMS)",
        min_value=0.05,
        max_value=1.0,
        value=detector.iou_threshold,
        step=0.05,
        help="Intersection over Union threshold for non-maximum suppression.",
    )

    st.markdown("---")

    # ── Apply / Load ────────────────────────────────────────────────
    col_load, col_update = st.columns(2)
    with col_load:
        if st.button("🚀 Load / Reload Model", use_container_width=True, type="primary"):
            with st.spinner(f"Loading {selected_model} on {device_str.upper()}..."):
                detector.update_thresholds(conf, iou)
                success = detector.load_model(selected_model, device_str)
            if success:
                st.success(f"✅ {selected_model} loaded on {device_str.upper()}")
                st.rerun()
            else:
                st.error("❌ Failed to load model. Check console for details.")

    with col_update:
        if st.button("💾 Update Thresholds", use_container_width=True):
            detector.update_thresholds(conf, iou)
            st.success(f"✅ Thresholds updated — Conf: {conf:.2f}, IoU: {iou:.2f}")

    # ── Performance stats ───────────────────────────────────────────
    if detector.is_loaded:
        st.markdown("---")
        st.markdown("##### 📈 Model Performance Info")
        p1, p2 = st.columns(2)
        with p1:
            param_count = sum(p.numel() for p in detector.model.model.parameters()) / 1e6
            st.markdown(
                metric_card("Parameters", f"{param_count:.1f}M"),
                unsafe_allow_html=True,
            )
        with p2:
            classes = len(detector.model.names)
            st.markdown(
                metric_card("Classes", str(classes), "COCO dataset"),
                unsafe_allow_html=True,
            )
