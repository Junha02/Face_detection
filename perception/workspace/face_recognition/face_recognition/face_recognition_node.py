#!/usr/bin/env python3
"""
ETRI Patrol Robot - Face Recognition ROS2 Node
Subscribes to RealSense image, performs face detection (YOLOv12-Face) and recognition (ArcFace)

Stage 1: Face detection using YOLOv12n-face model
Stage 2: Face recognition using InsightFace ArcFace embedding + cosine similarity
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
from std_msgs.msg import Header
from cv_bridge import CvBridge
import cv2
import numpy as np
import os
import time

# Import face detection and recognition modules
from face_recognition.face_detector import FaceDetector
from face_recognition.face_recognizer import FaceRecognizer

# Import custom messages (generated after colcon build)
try:
    from face_recognition.msg import FaceRecognitionResult, FaceRecognitionArray
    CUSTOM_MSG_AVAILABLE = True
except ImportError:
    CUSTOM_MSG_AVAILABLE = False
    print("[WARN] Custom messages not available. Run 'colcon build' first.")


class FaceRecognitionNode(Node):
    """ROS2 Node for Face Detection and Recognition"""

    def __init__(self):
        super().__init__('face_recognition_node')
        
        # Declare parameters
        self.declare_parameter('image_topic', '/camera/camera/color/image_rect_raw/compressed')
        self.declare_parameter('result_topic', '/face_recognition/results')
        self.declare_parameter('annotated_image_topic', '/face_recognition/annotated_image')
        self.declare_parameter('detector_model', '/workspace/models/yolov12n-face.pt')
        self.declare_parameter('similarity_threshold', 0.5)
        self.declare_parameter('detection_conf', 0.5)
        self.declare_parameter('database_path', '/workspace/database/known_faces.pkl')
        self.declare_parameter('show_display', False)
        self.declare_parameter('alert_cooldown', 3.0)
        
        # Get parameters
        image_topic = self.get_parameter('image_topic').value
        result_topic = self.get_parameter('result_topic').value
        annotated_image_topic = self.get_parameter('annotated_image_topic').value
        detector_model = self.get_parameter('detector_model').value
        similarity_threshold = self.get_parameter('similarity_threshold').value
        detection_conf = self.get_parameter('detection_conf').value
        self.database_path = self.get_parameter('database_path').value
        self.show_display = self.get_parameter('show_display').value
        self.alert_cooldown = self.get_parameter('alert_cooldown').value
        
        self.get_logger().info("=" * 50)
        self.get_logger().info("ETRI Patrol Robot - Face Recognition Node")
        self.get_logger().info("Stage 1: YOLOv12n-face Detection")
        self.get_logger().info("Stage 2: ArcFace Recognition")
        self.get_logger().info("=" * 50)
        
        # Initialize CvBridge
        self.bridge = CvBridge()
        
        # Stage 1: Initialize Face Detector (YOLOv12-Face)
        self.get_logger().info("[1/2] Initializing Face Detector (YOLOv12-Face)...")
        self.detector = FaceDetector(
            model_path=detector_model,
            conf_threshold=detection_conf
        )
        
        # Stage 2: Initialize Face Recognizer (ArcFace)
        self.get_logger().info("[2/2] Initializing Face Recognizer (ArcFace)...")
        self.recognizer = FaceRecognizer(
            similarity_threshold=similarity_threshold
        )
        
        # Load known faces database
        if os.path.exists(self.database_path):
            self.recognizer.load_database(self.database_path)
            self.get_logger().info(f"Loaded {len(self.recognizer.known_faces)} known faces from database")
        else:
            self.get_logger().warn(f"Database not found: {self.database_path}")
            self.get_logger().warn("Run registration first to create the database.")
        
        # Create subscriber for RealSense image
        # Auto-detect if topic is compressed based on topic name
        self.use_compressed = 'compressed' in image_topic.lower()
        
        if self.use_compressed:
            self.image_sub = self.create_subscription(
                CompressedImage,
                image_topic,
                self.compressed_image_callback,
                10
            )
            self.get_logger().info(f"Subscribed to (compressed): {image_topic}")
        else:
            self.image_sub = self.create_subscription(
                Image,
                image_topic,
                self.image_callback,
                10
            )
            self.get_logger().info(f"Subscribed to (raw): {image_topic}")
        
        # Create publisher for recognition results
        if CUSTOM_MSG_AVAILABLE:
            self.result_pub = self.create_publisher(
                FaceRecognitionArray,
                result_topic,
                10
            )
            self.get_logger().info(f"Publishing results to: {result_topic}")
        else:
            self.result_pub = None
            self.get_logger().warn("Result publisher disabled (custom messages not built)")
        
        # Create publisher for annotated image (for rqt_image_view / rviz2)
        self.annotated_image_pub = self.create_publisher(
            Image,
            annotated_image_topic,
            10
        )
        self.get_logger().info(f"Publishing annotated image to: {annotated_image_topic}")
        
        # For FPS calculation
        self.frame_count = 0
        self.fps_start_time = time.time()
        self.fps = 0.0
        
        # For alert cooldown
        self.last_alert_time = 0.0
        
        self.get_logger().info("=" * 50)
        self.get_logger().info("Node Ready! Waiting for images...")
        self.get_logger().info("=" * 50)

    def compressed_image_callback(self, msg: CompressedImage):
        """Process incoming compressed image from RealSense"""
        try:
            # Convert CompressedImage to OpenCV format
            np_arr = np.frombuffer(msg.data, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if frame is None:
                self.get_logger().error("Failed to decode compressed image")
                return
        except Exception as e:
            self.get_logger().error(f"Failed to convert compressed image: {e}")
            return
        
        # Process frame through 2-stage pipeline
        self._process_and_publish(frame, msg.header)

    def image_callback(self, msg: Image):
        """Process incoming image from RealSense"""
        try:
            # Convert ROS Image to OpenCV format
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f"Failed to convert image: {e}")
            return
        
        # Process frame through 2-stage pipeline
        self._process_and_publish(frame, msg.header)

    def _process_and_publish(self, frame: np.ndarray, header: Header):
        """Common processing logic for both raw and compressed images"""
        # Process frame through 2-stage pipeline
        annotated_frame, results = self.process_frame(frame)
        
        # Publish results
        if self.result_pub is not None and CUSTOM_MSG_AVAILABLE:
            self.publish_results(header, results)
        
        # Check for unknown faces and log alert
        current_time = time.time()
        for result in results:
            if not result['is_known']:
                if current_time - self.last_alert_time > self.alert_cooldown:
                    self.get_logger().warn("ALERT: Unknown person detected!")
                    self.last_alert_time = current_time
                    break  # Only one alert per cooldown period
        
        # Calculate FPS
        self.frame_count += 1
        if self.frame_count >= 10:
            elapsed = time.time() - self.fps_start_time
            self.fps = self.frame_count / elapsed if elapsed > 0 else 0
            self.frame_count = 0
            self.fps_start_time = time.time()
        
        # Add FPS and status to frame
        status_text = f"FPS: {self.fps:.1f} | Faces: {len(results)}"
        cv2.putText(annotated_frame, status_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Publish annotated image to ROS topic (for rqt_image_view / rviz2)
        try:
            annotated_msg = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
            annotated_msg.header = header
            self.annotated_image_pub.publish(annotated_msg)
        except Exception as e:
            self.get_logger().error(f"Failed to publish annotated image: {e}")
        
        # Display with OpenCV (optional, requires GUI support)
        if self.show_display:
            try:
                cv2.imshow("ETRI Patrol Robot - Face Detection", annotated_frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    self.get_logger().info("Quit signal received")
                    rclpy.shutdown()
            except Exception as e:
                self.get_logger().warn(f"Cannot display window (GUI not available): {e}")
                self.show_display = False  # Disable further attempts

    def process_frame(self, frame: np.ndarray) -> tuple:
        """
        Process a single frame through 2-stage face recognition pipeline
        
        Stage 1: Face detection using YOLOv12n-face
        Stage 2: Face recognition using ArcFace embedding + cosine similarity
        
        Args:
            frame: Input BGR frame
            
        Returns:
            Tuple of (annotated_frame, results_list)
            Each result contains: name, similarity, bbox, is_known
        """
        # Stage 1: Face Detection (YOLOv12-Face)
        faces = self.detector.detect(frame)
        
        results = []
        labels = []
        colors = []
        
        # Stage 2: Face Recognition (ArcFace)
        for face in faces:
            face_crop = face['face_crop']
            bbox = face['bbox']
            
            # Get recognition result from ArcFace embedding + cosine similarity
            name, similarity = self.recognizer.recognize(face_crop)
            is_known = name != "Unknown"
            
            results.append({
                'name': name,
                'similarity': similarity,
                'bbox': bbox,
                'is_known': is_known
            })
            
            # Prepare labels and colors for visualization
            if is_known:
                labels.append(f"{name} ({similarity:.2f})")
                colors.append((0, 255, 0))  # Green for known faces
            else:
                labels.append(f"Unknown ({similarity:.2f})")
                colors.append((0, 0, 255))  # Red for unknown faces
        
        # Draw detections on frame
        annotated = self.detector.draw_detections(frame, faces, labels, colors)
        
        return annotated, results

    def publish_results(self, header: Header, results: list):
        """Publish recognition results to ROS2 topic"""
        msg = FaceRecognitionArray()
        msg.header = header
        
        for result in results:
            face_msg = FaceRecognitionResult()
            face_msg.name = result['name']
            face_msg.similarity = float(result['similarity'])
            face_msg.bbox = [int(x) for x in result['bbox']]
            face_msg.is_known = result['is_known']
            msg.faces.append(face_msg)
        
        self.result_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    
    node = FaceRecognitionNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Shutting down...")
    finally:
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass  # GUI not available
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
