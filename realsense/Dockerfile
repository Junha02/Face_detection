# RealSense + ROS Humble for ARM64 (Jetson)
FROM metagoto/realsense_humble:latest-arm64

ENV DEBIAN_FRONTEND=noninteractive

# Setup bashrc for convenience (workspace is at /ros2_ws in this image)
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc && \
    echo "source /ros2_ws/install/setup.bash 2>/dev/null || true" >> ~/.bashrc

CMD ["bash"]
