"""
Face Detection Module using YOLOv12-Face
ETRI Patrol Robot Project - Face Detection Stage (Stage 1)
"""

import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Tuple, Optional


class FaceDetector:
    """YOLOv12-Face based face detector"""
    
    def __init__(self, model_path: str = "/workspace/models/yolov12n-face.pt", conf_threshold: float = 0.5):
        """
        Initialize the face detector
        
        Args:
            model_path: Path to YOLOv12-Face weights
            conf_threshold: Confidence threshold for face detection
        """
        self.model = YOLO(model_path)
        self.conf_threshold = conf_threshold
        print(f"[FaceDetector] Loaded model from {model_path}")
    
    def detect(self, frame: np.ndarray) -> List[dict]:
        """
        Detect faces in a frame
        
        Args:
            frame: BGR image (OpenCV format)
            
        Returns:
            List of detected faces with bbox and confidence
            Each dict contains: {
                'bbox': (x1, y1, x2, y2),
                'confidence': float,
                'face_crop': np.ndarray (cropped face image)
            }
        """
        results = self.model(frame, conf=self.conf_threshold, verbose=False)
        
        faces = []
        if len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes
            for i in range(len(boxes)):
                xyxy = boxes.xyxy[i].cpu().numpy().astype(int)
                conf = float(boxes.conf[i].cpu().numpy())
                
                x1, y1, x2, y2 = xyxy
                
                # Ensure coordinates are within frame bounds
                h, w = frame.shape[:2]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)
                
                # Crop face from frame
                face_crop = frame[y1:y2, x1:x2].copy()
                
                faces.append({
                    'bbox': (x1, y1, x2, y2),
                    'confidence': conf,
                    'face_crop': face_crop
                })
        
        return faces
    
    def draw_detections(self, frame: np.ndarray, faces: List[dict], 
                       labels: Optional[List[str]] = None,
                       colors: Optional[List[Tuple[int, int, int]]] = None) -> np.ndarray:
        """
        Draw bounding boxes on frame
        
        Args:
            frame: Original frame
            faces: List of detected faces from detect()
            labels: Optional labels for each face
            colors: Optional colors for each bbox (BGR format)
            
        Returns:
            Frame with drawn bounding boxes
        """
        result = frame.copy()
        
        for i, face in enumerate(faces):
            x1, y1, x2, y2 = face['bbox']
            conf = face['confidence']
            
            # Default color: green for known, red for unknown
            color = colors[i] if colors else (0, 255, 0)
            label = labels[i] if labels else f"Face {conf:.2f}"
            
            # Draw bounding box
            cv2.rectangle(result, (x1, y1), (x2, y2), color, 2)
            
            # Draw label background
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(result, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), color, -1)
            
            # Draw label text
            cv2.putText(result, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return result


if __name__ == "__main__":
    # Test face detector with webcam
    detector = FaceDetector()
    cap = cv2.VideoCapture(0)
    
    print("Press 'q' to quit")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        faces = detector.detect(frame)
        result = detector.draw_detections(frame, faces)
        
        cv2.imshow("Face Detection", result)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
