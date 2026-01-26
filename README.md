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

## 📋 Features

- ✅ Real-time face detection using YOLOv12-Face
- ✅ High-accuracy face recognition using ArcFace embeddings
- ✅ ROS2 integration with custom message types
- ✅ Persistent face database with pickle serialization
- ✅ Configurable similarity thresholds
- ✅ Annotated image visualization
- ✅ Unknown person alert system
- ✅ Docker containerization for easy deployment
- ✅ NVIDIA GPU acceleration support

## 🚀 Quick Start

### Prerequisites

- Docker with NVIDIA Container Toolkit
- NVIDIA Jetson device (or compatible GPU)
- RealSense camera (or compatible image source)

### Building the Docker Image

```bash
cd perception
docker-compose build
```

### Running the Container

```bash
docker-compose up -d
docker-compose exec face-recognition bash
```

### Building the ROS2 Workspace

Inside the container:

```bash
cd /root/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

### Registering Faces

Before running recognition, register known faces to the database:

```bash
python3 /workspace/face_recognition/face_recognition/register_face.py \
    --name "PersonName" \
    --image /workspace/database/person_image.jpg \
    --database /workspace/database/known_faces.pkl
```

### Launching the Node

```bash
ros2 launch face_recognition face_recognition.launch.py
```

Or with custom parameters:

```bash
ros2 launch face_recognition face_recognition.launch.py \
    image_topic:=/camera/camera/color/image_rect_raw/compressed \
    similarity_threshold:=0.6 \
    detection_conf:=0.5 \
    show_display:=true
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

## 📦 Dependencies and Attributions

### Core Libraries

#### [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)
- **License**: AGPL-3.0
- **Purpose**: YOLOv12-Face model inference
- **GitHub**: https://github.com/ultralytics/ultralytics
- **Docker Image**: `ultralytics/ultralytics:latest-jetson-jetpack6`
  - **Source**: https://hub.docker.com/r/ultralytics/ultralytics

#### [InsightFace](https://github.com/deepinsight/insightface)
- **License**: MIT
- **Purpose**: ArcFace face recognition model
- **GitHub**: https://github.com/deepinsight/insightface
- **PyPI**: `insightface`

#### [ONNX Runtime GPU](https://github.com/microsoft/onnxruntime)
- **License**: MIT
- **Purpose**: GPU-accelerated inference for InsightFace models
- **GitHub**: https://github.com/microsoft/onnxruntime
- **PyPI**: `onnxruntime-gpu`

#### [OpenCV (cv2)](https://opencv.org/)
- **License**: Apache 2.0
- **Purpose**: Image processing and visualization
- **Website**: https://opencv.org/
- **GitHub**: https://github.com/opencv/opencv

#### [NumPy](https://numpy.org/)
- **License**: BSD-3-Clause
- **Purpose**: Numerical computations
- **GitHub**: https://github.com/numpy/numpy
- **PyPI**: `numpy`

### ROS2 Components

#### [ROS2 Humble](https://docs.ros.org/en/humble/)
- **License**: Apache 2.0
- **Purpose**: Robot Operating System 2 framework
- **Website**: https://docs.ros.org/en/humble/
- **Installation**: Official ROS2 apt repository

#### [cv_bridge](https://github.com/ros-perception/vision_opencv)
- **License**: BSD-3-Clause
- **Purpose**: ROS2-OpenCV image conversion
- **GitHub**: https://github.com/ros-perception/vision_opencv
- **Branch**: `humble`

#### [image_transport](https://github.com/ros-perception/image_common)
- **License**: BSD-3-Clause
- **Purpose**: ROS2 image transport utilities
- **GitHub**: https://github.com/ros-perception/image_common
- **Branch**: `humble`

### ROS2 Message Dependencies

- `sensor_msgs` - Standard ROS2 sensor message types
- `std_msgs` - Standard ROS2 message types
- `geometry_msgs` - Standard ROS2 geometry message types

### Build Tools

- `colcon` - ROS2 build system
- `ament_cmake` - ROS2 CMake build system
- `setuptools` - Python package building

## 📁 Project Structure

```
perception/
├── Dockerfile                 # Docker image definition
├── docker-compose.yaml        # Docker Compose configuration
├── ros_entrypoint.sh         # Container entrypoint script
└── workspace/
    ├── face_recognition/     # ROS2 package
    │   ├── face_recognition/ # Python package
    │   │   ├── face_detector.py      # YOLOv12-Face detector
    │   │   ├── face_recognizer.py    # ArcFace recognizer
    │   │   ├── face_recognition_node.py  # ROS2 node
    │   │   └── register_face.py      # Face registration utility
    │   ├── launch/
    │   │   └── face_recognition.launch.py
    │   ├── msg/
    │   │   ├── FaceRecognitionResult.msg
    │   │   └── FaceRecognitionArray.msg
    │   ├── CMakeLists.txt
    │   ├── package.xml
    │   └── setup.py
    └── models/
        └── yolov12n-face.pt  # YOLOv12-Face model weights
```

## 🔧 Development

### Building the Package

```bash
cd /root/ros2_ws
colcon build --symlink-install --packages-select face_recognition
source install/setup.bash
```

### Testing Individual Components

#### Test Face Detector

```bash
python3 /workspace/face_recognition/face_recognition/face_detector.py
```

#### Test Face Recognizer

```bash
python3 /workspace/face_recognition/face_recognition/face_recognizer.py
```

### Viewing Results

#### Using rqt_image_view

```bash
ros2 run rqt_image_view rqt_image_view /face_recognition/annotated_image
```

#### Using rviz2

```bash
rviz2
# Add Image display and set topic to /face_recognition/annotated_image
```

## 📝 Custom Messages

The package defines custom ROS2 messages:

### FaceRecognitionResult.msg
```
string name              # Name of recognized person ("Unknown" if not recognized)
float32 similarity       # Cosine similarity score (0.0 - 1.0)
int32[4] bbox            # Bounding box [x1, y1, x2, y2]
bool is_known            # True if face matches known person above threshold
```

### FaceRecognitionArray.msg
```
std_msgs/Header header
FaceRecognitionResult[] faces
```

## 🐛 Troubleshooting

### Model Not Found

Ensure the YOLOv12-Face model is present:
```bash
ls -lh /workspace/models/yolov12n-face.pt
```

### Database Not Found

Register faces first:
```bash
python3 /workspace/face_recognition/face_recognition/register_face.py \
    --name "TestUser" --image /path/to/image.jpg
```

### GPU Not Available

Check NVIDIA runtime:
```bash
nvidia-smi
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

### OpenCV Display Issues

If GUI is not available, set `show_display:=false` in launch parameters.

## 📄 License

This project is licensed under the MIT License.

## 👥 Maintainer

- **Junha** - junha@example.com

## 🙏 Acknowledgments

- **Ultralytics** for YOLOv12 implementation
- **DeepInsight** for InsightFace and ArcFace models
- **ROS2 Community** for the robotics framework
- **OpenCV** for computer vision tools

---