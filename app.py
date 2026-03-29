import streamlit as st
import torch
import cv2
import numpy as np
from PIL import Image
import tempfile
import time
import database

# -----------------------------
# Database
# -----------------------------
conn = database.create_connection()
database.create_table(conn)

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="Vision Companion",
    layout="wide",
    page_icon="🎯"
)

st.title("Vision Companion – Object Detection System")

# -----------------------------
# Load YOLOv5 Model
# -----------------------------
@st.cache_resource
def load_model():
    model = torch.hub.load(
        "ultralytics/yolov5",
        "custom",
        path="model/yolov5.pt",
        force_reload=False
    )
    return model

model = load_model()

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("Settings")

confidence = st.sidebar.slider(
    "Confidence Threshold",
    0.0,
    1.0,
    0.25
)

mode = st.sidebar.selectbox(
    "Select Mode",
    [
        "Image Detection",
        "Video Detection",
        "Webcam Detection",
        "History"
    ]
)

# -----------------------------
# Image Detection
# -----------------------------
def detect_image(uploaded_file):
    image = Image.open(uploaded_file)
    img_array = np.array(image)

    start = time.time()

    results = model(img_array)
    
    database.insert_detection(conn, uploaded_file.name, results.xyxy[0])

    results.render()

    end = time.time()

    detected_img = results.ims[0]
    
    # Count objects
    object_count = len(results.xyxy[0])
    cv2.putText(detected_img, f"Objects: {object_count}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)


    st.image(
        detected_img,
        caption="Detected Image",
        use_column_width=True
    )

    st.success(
        f"Inference Time: {round(end - start, 2)} seconds"
    )


# -----------------------------
# Video Detection
# -----------------------------
def detect_video(video_file):

    tfile = tempfile.NamedTemporaryFile(delete=False)
    tfile.write(video_file.read())

    cap = cv2.VideoCapture(tfile.name)

    stframe = st.empty()
    
    prev_time = 0
    
    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:
            break

        results = model(frame)
        results.render()

        # Calculate FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time)
        prev_time = curr_time

        frame = results.ims[0]
        
        # Display FPS
        cv2.putText(frame, f"FPS: {int(fps)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Count objects
        object_count = len(results.xyxy[0])
        cv2.putText(frame, f"Objects: {object_count}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        stframe.image(
            frame,
            channels="BGR"
        )

    cap.release()


# -----------------------------
# Webcam Detection
# -----------------------------
def detect_webcam():

    cap = cv2.VideoCapture(0)

    stframe = st.empty()

    stop = st.button("Stop Webcam")
    
    prev_time = 0

    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:
            break

        results = model(frame)
        results.render()

        # Calculate FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time)
        prev_time = curr_time

        frame = results.ims[0]
        
        # Display FPS
        cv2.putText(frame, f"FPS: {int(fps)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Count objects
        object_count = len(results.xyxy[0])
        cv2.putText(frame, f"Objects: {object_count}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        stframe.image(
            frame,
            channels="BGR"
        )

        if stop:
            break

    cap.release()


# -----------------------------
# UI Logic
# -----------------------------
if mode == "Image Detection":

    uploaded_file = st.file_uploader(
        "Upload Image",
        type=["jpg", "png", "jpeg"]
    )

    if uploaded_file:

        detect_image(uploaded_file)


elif mode == "Video Detection":

    video_file = st.file_uploader(
        "Upload Video",
        type=["mp4", "avi"]
    )

    if video_file:

        detect_video(video_file)


elif mode == "Webcam Detection":

    if st.button("Start Webcam"):

        detect_webcam()

elif mode == "History":

    st.title("Detection History")

    detections = database.get_all_detections(conn)

    if detections:
        st.table(detections)
    else:
        st.info("No detections found.")
