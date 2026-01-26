#!/usr/bin/env python3
"""
Utility script to register faces to the database
Usage: python register_face.py --name "Junha" --image /workspace/database/base_image.jpg
"""

import argparse
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from face_recognizer import FaceRecognizer


def main():
    parser = argparse.ArgumentParser(description='Register a face to the database')
    parser.add_argument('--name', type=str, required=True,
                       help='Name of the person to register')
    parser.add_argument('--image', type=str, required=True,
                       help='Path to the image file')
    parser.add_argument('--database', type=str, 
                       default='/workspace/database/known_faces.pkl',
                       help='Path to the database file')
    parser.add_argument('--threshold', type=float, default=0.5,
                       help='Similarity threshold')
    
    args = parser.parse_args()
    
    # Check if image exists
    if not os.path.exists(args.image):
        print(f"Error: Image file not found: {args.image}")
        return 1
    
    print("=" * 50)
    print("Face Registration Utility")
    print("=" * 50)
    
    # Initialize recognizer
    print("\nInitializing Face Recognizer (ArcFace)...")
    recognizer = FaceRecognizer(similarity_threshold=args.threshold)
    
    # Load existing database if exists
    if os.path.exists(args.database):
        recognizer.load_database(args.database)
        print(f"Existing faces in database: {list(recognizer.known_faces.keys())}")
    
    # Register new face
    print(f"\nRegistering face: {args.name}")
    print(f"Image: {args.image}")
    
    success = recognizer.register_from_file(args.name, args.image)
    
    if success:
        # Save database
        recognizer.save_database(args.database)
        print(f"\nSuccess! Database saved to: {args.database}")
        print(f"Total registered faces: {list(recognizer.known_faces.keys())}")
        return 0
    else:
        print("\nFailed to register face. Please check the image.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
