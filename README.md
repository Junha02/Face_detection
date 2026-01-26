# Face Detection and Recognition

A ROS2-based face detection and recognition system for patrol robots, implementing a two-stage pipeline using YOLOv12-Face for detection and ArcFace (InsightFace) for recognition.

## 🎯 Overview

This project provides a complete face recognition solution that:
- **Stage 1**: Detects faces in real-time using YOLOv12-Face model
- **Stage 2**: Recognizes detected faces using ArcFace embeddings with cosine similarity matching

The system is designed to run on NVIDIA Jetson devices with ROS2 Humble, processing images from RealSense cameras and publishing recognition results via ROS2 topics.

## 🏗️ Architecture

```
RealSense Camera → ROS2 Image Topic → Face Detection (YOLOv12) → Face Recognition (ArcFace) → ROS2 Results Topic
```

### Components

- **Face Detector**: YOLOv12n-face model for fast and accurate face detection
- **Face Recognizer**: ArcFace-based embedding extraction and similarity matching
- **ROS2 Node**: Integrates detection and recognition into ROS2 ecosystem
- **Database**: Persistent storage of known face embeddings

## 🚀 Quick Start

### Prerequisites

- Docker with NVIDIA Container Toolkit
- NVIDIA Jetson device (or compatible GPU)
- camera(codebase : realsense)

### Running the Container

```bash
cd perception
docker compose up -d --build
```

### Registering Faces

Before running recognition, register known faces to the database:

```bash
python perception/workspace/face_recognition/face_recognition/register_face.py 
    --name "Junha" 
    --image /workspace/database/junha_image.jpg
```

### Launching the Node

```bash
ros2 launch face_recognition face_recognition.launch.py
```

## 📡 ROS2 Topics

### Subscribed Topics

- `/camera/camera/color/image_rect_raw/compressed` (default) - Compressed image from RealSense camera

### Published Topics

- `/face_recognition/results` - Face recognition results (`face_recognition/msg/FaceRecognitionArray`)
- `/face_recognition/annotated_image` - Annotated image with bounding boxes and labels (`sensor_msgs/msg/Image`)

## ⚙️ Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `image_topic` | `/camera/camera/color/image_rect_raw/compressed` | Input image topic |
| `result_topic` | `/face_recognition/results` | Output results topic |
| `annotated_image_topic` | `/face_recognition/annotated_image` | Annotated image topic |
| `detector_model` | `/workspace/models/yolov12n-face.pt` | Path to YOLOv12-Face model |
| `similarity_threshold` | `0.5` | Cosine similarity threshold (0.0-1.0) |
| `detection_conf` | `0.5` | Detection confidence threshold (0.0-1.0) |
| `database_path` | `/workspace/database/known_faces.pkl` | Path to face database |
| `show_display` | `false` | Show OpenCV visualization window |
| `alert_cooldown` | `3.0` | Alert cooldown period (seconds) |
