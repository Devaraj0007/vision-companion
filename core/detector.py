"""
YOLOv5 Detection Wrapper for Vision Companion.
Handles model loading, inference, and result formatting.
"""

import time
import torch
import cv2
import numpy as np
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MODEL_DIR = Path(__file__).resolve().parent.parent
AVAILABLE_MODELS = {
    "yolov5s": MODEL_DIR / "yolov5s.pt",
    "yolov5m": "yolov5m",  # will download if not present
    "yolov5l": MODEL_DIR / "yolov5l.pt",
}

# ---------------------------------------------------------------------------
# Detector class
# ---------------------------------------------------------------------------

class Detector:
    """Singleton-style YOLOv5 detector."""

    def __init__(self):
        self.model = None
        self.model_name: str = ""
        self.device: str = "cpu"
        self.conf_threshold: float = 0.25
        self.iou_threshold: float = 0.45

    # ------------------------------------------------------------------
    # Model lifecycle
    # ------------------------------------------------------------------

    def load_model(self, model_name: str = "yolov5s", device: str = "cpu") -> bool:
        """Load a YOLOv5 model. Returns True on success."""
        try:
            model_path = AVAILABLE_MODELS.get(model_name, model_name)
            self.model = torch.hub.load(
                str(MODEL_DIR),
                "custom",
                path=str(model_path),
                source="local",
                force_reload=False,
            )
            self.model.conf = self.conf_threshold
            self.model.iou = self.iou_threshold
            self.device = device
            self.model.to(device)
            self.model_name = model_name
            return True
        except Exception as e:
            print(f"[Detector] Failed to load model: {e}")
            return False

    @property
    def is_loaded(self) -> bool:
        return self.model is not None

    def update_thresholds(self, conf: float, iou: float):
        self.conf_threshold = conf
        self.iou_threshold = iou
        if self.model:
            self.model.conf = conf
            self.model.iou = iou

    # ------------------------------------------------------------------
    # Inference
    # ------------------------------------------------------------------

    def detect_image(self, image: np.ndarray) -> dict:
        """
        Run detection on a single image (BGR numpy array).
        Returns dict with rendered image, detections list, and timing info.
        """
        if not self.is_loaded:
            return {"error": "Model not loaded"}

        start = time.time()
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.model(rgb)
        elapsed = time.time() - start

        # Parse detections ------------------------------------------------
        df = results.pandas().xyxy[0]
        detections = []
        for _, row in df.iterrows():
            detections.append({
                "class": row["name"],
                "confidence": round(float(row["confidence"]) * 100, 1),
                "bbox": [int(row["xmin"]), int(row["ymin"]),
                         int(row["xmax"]), int(row["ymax"])],
            })

        # Render bounding boxes -------------------------------------------
        rendered = self._draw_boxes(image.copy(), detections)

        return {
            "image": rendered,
            "detections": detections,
            "time_ms": round(elapsed * 1000, 1),
            "count": len(detections),
        }

    def detect_frame(self, frame: np.ndarray) -> tuple[np.ndarray, list, float]:
        """Lightweight per-frame detection for video/webcam."""
        if not self.is_loaded:
            return frame, [], 0.0

        start = time.time()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.model(rgb)
        elapsed = time.time() - start

        df = results.pandas().xyxy[0]
        detections = []
        for _, row in df.iterrows():
            detections.append({
                "class": row["name"],
                "confidence": round(float(row["confidence"]) * 100, 1),
                "bbox": [int(row["xmin"]), int(row["ymin"]),
                         int(row["xmax"]), int(row["ymax"])],
            })

        rendered = self._draw_boxes(frame.copy(), detections)
        return rendered, detections, elapsed

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _draw_boxes(image: np.ndarray, detections: list) -> np.ndarray:
        """Draw bounding boxes, labels, and confidence on the image."""
        palette = [
            (0, 212, 170), (255, 179, 71), (255, 107, 107),
            (0, 139, 139), (147, 112, 219), (30, 144, 255),
            (255, 215, 0), (50, 205, 50), (255, 105, 180),
            (0, 191, 255),
        ]

        for i, det in enumerate(detections):
            color = palette[i % len(palette)]
            x1, y1, x2, y2 = det["bbox"]
            label = f'{det["class"]} {det["confidence"]:.1f}%'

            # Box
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)

            # Label background
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
            cv2.rectangle(image, (x1, y1 - th - 10), (x1 + tw + 6, y1), color, -1)
            cv2.putText(image, label, (x1 + 3, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)

        return image

    # ------------------------------------------------------------------
    # Class summary
    # ------------------------------------------------------------------

    @staticmethod
    def class_summary(detections: list) -> dict:
        """Return {class_name: count} from a list of detections."""
        summary: dict[str, int] = {}
        for d in detections:
            cls = d["class"]
            summary[cls] = summary.get(cls, 0) + 1
        return summary
