#!/usr/bin/env python3
"""
Launch file for ETRI Patrol Robot Face Recognition Node

Stage 1: Face detection using YOLOv12n-face
Stage 2: Face recognition using ArcFace embedding + cosine similarity
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Declare launch arguments
    image_topic_arg = DeclareLaunchArgument(
        'image_topic',
        default_value='/camera/camera/color/image_rect_raw/compressed',
        description='RealSense image topic to subscribe'
    )
    
    result_topic_arg = DeclareLaunchArgument(
        'result_topic',
        default_value='/face_recognition/results',
        description='Topic to publish recognition results'
    )
    
    annotated_image_topic_arg = DeclareLaunchArgument(
        'annotated_image_topic',
        default_value='/face_recognition/annotated_image',
        description='Topic to publish annotated image (for rqt_image_view / rviz2)'
    )
    
    detector_model_arg = DeclareLaunchArgument(
        'detector_model',
        default_value='/workspace/models/yolov12n-face.pt',
        description='Path to YOLOv12-Face model weights'
    )
    
    similarity_threshold_arg = DeclareLaunchArgument(
        'similarity_threshold',
        default_value='0.5',
        description='Cosine similarity threshold for face recognition (0.0 - 1.0)'
    )
    
    detection_conf_arg = DeclareLaunchArgument(
        'detection_conf',
        default_value='0.5',
        description='Face detection confidence threshold (0.0 - 1.0)'
    )
    
    database_path_arg = DeclareLaunchArgument(
        'database_path',
        default_value='/workspace/database/known_faces.pkl',
        description='Path to known faces database'
    )
    
    show_display_arg = DeclareLaunchArgument(
        'show_display',
        default_value='false',
        description='Show OpenCV window with detection results (requires GUI)'
    )
    
    alert_cooldown_arg = DeclareLaunchArgument(
        'alert_cooldown',
        default_value='3.0',
        description='Cooldown time between alerts (seconds)'
    )
    
    # Face Recognition Node (Stage 1 + Stage 2)
    face_recognition_node = Node(
        package='face_recognition',
        executable='face_recognition_node.py',
        name='face_recognition_node',
        output='screen',
        parameters=[{
            'image_topic': LaunchConfiguration('image_topic'),
            'result_topic': LaunchConfiguration('result_topic'),
            'annotated_image_topic': LaunchConfiguration('annotated_image_topic'),
            'detector_model': LaunchConfiguration('detector_model'),
            'detection_conf': LaunchConfiguration('detection_conf'),
            'show_display': LaunchConfiguration('show_display'),
            'similarity_threshold': LaunchConfiguration('similarity_threshold'),
            'database_path': LaunchConfiguration('database_path'),
            'alert_cooldown': LaunchConfiguration('alert_cooldown'),
        }]
    )
    
    return LaunchDescription([
        image_topic_arg,
        result_topic_arg,
        annotated_image_topic_arg,
        detector_model_arg,
        detection_conf_arg,
        show_display_arg,
        similarity_threshold_arg,
        database_path_arg,
        alert_cooldown_arg,
        face_recognition_node,
    ])
