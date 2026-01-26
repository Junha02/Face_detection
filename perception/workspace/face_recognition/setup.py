from setuptools import setup, find_packages
import os
from glob import glob

package_name = 'face_recognition'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Include launch files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Junha',
    maintainer_email='junha@example.com',
    description='ETRI Patrol Robot - Face Detection and Recognition using YOLOv8-Face and ArcFace',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'face_recognition_node = face_recognition.face_recognition_node:main',
        ],
    },
)
