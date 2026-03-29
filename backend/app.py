from flask import Flask, request, jsonify
import torch
import cv2
import numpy as np
from PIL import Image

app = Flask(__name__)

# -----------------------------
# Load Model
# -----------------------------
model = torch.hub.load(
    "ultralytics/yolov5",
    "custom",
    path="model/yolov5.pt",
    force_reload=False
)

# -----------------------------
# Detection API
# -----------------------------
@app.route("/detect", methods=["POST"])
def detect():

    file = request.files["file"]

    image = Image.open(file.stream)

    img_array = np.array(image)

    results = model(img_array)

    detections = []

    for *box, conf, cls in results.xyxy[0]:

        detections.append({
            "class": model.names[int(cls)],
            "confidence": float(conf),
            "bbox": [
                float(box[0]),
                float(box[1]),
                float(box[2]),
                float(box[3])
            ]
        })

    return jsonify(detections)


# -----------------------------
# Run Server
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
