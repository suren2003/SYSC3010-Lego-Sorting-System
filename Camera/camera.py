"""
camera.py

This module provides functionality for detecting the color of LEGO pieces using a camera. It captures images,
processes them to determine the dominant color, and updates the inventory system accordingly.

Classes:
- LegoColorCamera: A class that handles image capture, color detection, and inventory updates.

Functions:
- main: Demonstrates the usage of the LegoColorCamera class.

Dependencies:
- OpenCV (cv2): For image processing.
- NumPy: For numerical operations.
- GUI.api_client: For interacting with the inventory management system.

Example Usage:
>>> lego_cam = LegoColorCamera()
>>> lego_cam.process_image()
>>> lego_cam.delete_temp_image()
"""
import cv2
import numpy as np
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from GUI.api_client import take_image, update_inventory_item


class LegoColorCamera:
    def __init__(self, temp_image_folder="/tmp"):
        """
        Initializes the LegoColorCamera object.

        Parameters:
        - temp_image_folder (str): Path to the folder where temporary images will be saved.

        Example:
        >>> camera = LegoColorCamera(temp_image_folder="/tmp")
        """
        self.temp_image_folder = temp_image_folder
        self.temp_image_path = os.path.join(self.temp_image_folder, "captured_image.jpg")
        
        # Define color ranges in HSV for different LEGO colors
        self.COLOR_RANGES = {
            "red1": (np.array([0, 100, 20]), np.array([5, 255, 255])),
            "red2": (np.array([170, 100, 20]), np.array([180, 255, 255])),
            "orange": (np.array([6, 140, 50]), np.array([24, 255, 255])),
            "yellow": (np.array([22, 60, 140]), np.array([38, 255, 255])),
            "green": (np.array([36, 80, 50]), np.array([90, 255, 255])),
            "blue": (np.array([100, 150, 50]), np.array([120, 220, 240])),
            "purple": (np.array([130, 150, 80]), np.array([155, 255, 255])),
            "white": (np.array([0, 0, 210]), np.array([180, 25, 255])),
            "black": (np.array([0, 0, 0]), np.array([180, 100, 30])) 
        }

    def detect_color(self, frame):
        """
        Detects the dominant color in the provided image frame.

        Parameters:
        - frame (numpy.ndarray): The image frame in BGR format.

        Returns:
        - str: The name of the dominant color detected.

        Example:
        >>> frame = cv2.imread("image.jpg")
        >>> dominant_color = camera.detect_color(frame)
        >>> print(dominant_color)
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Initialize color pixel count
        color_counts = {color: 0 for color in self.COLOR_RANGES}

        # Loop through each color range and count the pixels
        for color, (lower, upper) in self.COLOR_RANGES.items():
            mask = cv2.inRange(hsv, lower, upper)
            color_counts[color] = cv2.countNonZero(mask)

        # Find the dominant color
        dominant_color = max(color_counts, key=color_counts.get)
        print(f"Dominant color detected: {dominant_color}")
        return dominant_color

    def process_image(self):
        """
        Captures an image, processes it to detect the dominant color, and updates the inventory.

        Returns:
        - str: The detected LEGO piece color.

        Example:
        >>> detected_color = camera.process_image()
        >>> print(detected_color)
        """
        take_image(self.temp_image_path)
        frame = cv2.imread(self.temp_image_path)

        if frame is None:
            print("Error: Failed to load image.")
            return None

        detected_color = self.detect_color(frame)
        
        if detected_color == 'red1' or detected_color == 'red2':
            detected_color = 'red'

        update_inventory_item(detected_color)

        print(f"Detected LEGO piece color: {detected_color}")

        return detected_color

    def delete_temp_image(self):
        """
        Deletes the temporary image file after processing.

        Example:
        >>> camera.delete_temp_image()
        """
        if os.path.exists(self.temp_image_path):
            os.remove(self.temp_image_path)
            print(f"Deleted temporary image: {self.temp_image_path}")
