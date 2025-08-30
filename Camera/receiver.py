"""
receiver.py

This module implements a gRPC server that listens for requests to perform actions related to LEGO color detection.
It uses the `LegoColorCamera` class to capture images and the `sendRotateToBin` function to send commands to the lazy Susan system.

Dependencies:
- gRPC for remote procedure calls
- Protocol Buffers for message serialization
- Camera module for LEGO color detection
- Messaging module for sending rotation commands

Classes:
- ColorDetectionReceiver: A gRPC servicer that handles requests to take photos and process LEGO pieces.

Functions:
- main: Starts the gRPC server and listens for incoming requests.
"""

import sys
import os
import time

# Add the project root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from Firebase import FirebaseAPI
from grpcComms import server
from grpcComms import messages_pb2
from grpcComms import messages_pb2_grpc
from google.protobuf import empty_pb2
from Camera.camera import LegoColorCamera
from Camera.messaging import sendRotateToBin, sendErrorOccurred
from GUI.api_client import update_inventory_item
import logging

class ColorDetectionReceiver(messages_pb2_grpc.grpcCommsServicer):
    """
    A gRPC servicer that handles requests for LEGO color detection and lazy Susan rotation.
    """

    def __init__(self):
        """
        Initializes the ColorDetectionReceiver.

        This method sets up the valid colors by fetching bin configurations from Firebase.

        Example:
        >>> receiver = ColorDetectionReceiver()
        """
        print("Initializing camera...")
        self.valid_colors = []  # Store bin configurations here
        self.update_bin_configs()  # Load bin configs at startup

    def update_bin_configs(self):
        """
        Fetches and updates the valid colors from Firebase.

        This method retrieves the bin configurations from Firebase and updates the list of valid colors.

        Example:
        >>> receiver.update_bin_configs()
        """
        print("Fetching bin configurations from Firebase...")
        data = FirebaseAPI.getBinConfigs()
        self.valid_colors = list(data.values())
        print("Updated valid colors:", self.valid_colors)

    def TakePhoto(self, request, context):
        """
        Handles the request to take a picture when 'inFrame' is True.

        This method captures an image using the `LegoColorCamera` class, detects the color of the LEGO piece,
        and sends a command to rotate the lazy Susan to the appropriate bin. If the detected color is invalid,
        it either sends the piece to the "misc" bin or raises an error.

        Parameters:
        - request (messages_pb2.TakePhotoRequest): The gRPC request containing the 'inFrame' flag.
        - context (grpc.ServicerContext): The gRPC context for the request.

        Returns:
        - empty_pb2.Empty: An empty response indicating the request was processed.

        Example:
        >>> # Assuming the gRPC server is running
        >>> request = messages_pb2.TakePhotoRequest(inFrame=True)
        >>> response = stub.TakePhoto(request)
        """
        if request.inFrame:
            print("Received signal: LEGO piece is in frame. Capturing image...")

            # Initialize the camera and process the image
            lego_cam = LegoColorCamera()
            detected_color = lego_cam.process_image()

            # Check if the detected color is valid
            if detected_color in self.valid_colors:
                update_inventory_item(detected_color)
                print("Sending the color:", detected_color)
                sendRotateToBin(detected_color)
            else:
                # If the detected color is not valid, send it to the "misc" bin if available
                if "misc" in self.valid_colors:
                    print(f"Detected color '{detected_color}' not found. Sending to 'misc' bin.")
                    update_inventory_item("misc")
                    sendRotateToBin("misc")
                else:
                    # Raise an error if no "misc" bin is configured
                    print(f"Detected color '{detected_color}' is not in valid colors and no 'misc' bin found.")
                    sendErrorOccurred("Error: Camera detected an invalid colour (not in ColourEnums)")
                    raise RuntimeError("Error: Camera detected an invalid colour (not in ColourEnums)")

            # Delete the temporary image after processing
            lego_cam.delete_temp_image()

        return empty_pb2.Empty()

    def UpdateConfig(self, request, context):
        """
        Asynchronously receives an update config request.

        This method updates the bin configurations by fetching the latest valid colors from Firebase.

        Parameters:
        - request (messages_pb2.UpdateConfigRequest): The gRPC request to update the configuration.
        - context (grpc.ServicerContext): The gRPC context for the request.

        Returns:
        - empty_pb2.Empty: An empty response indicating the request was processed.

        Example:
        >>> # Assuming the gRPC server is running
        >>> request = messages_pb2.UpdateConfigRequest()
        >>> response = stub.UpdateConfig(request)
        """
        print("Camera: received updateConfig request")
        self.update_bin_configs()  # Update valid colors when config changes
        return empty_pb2.Empty()

if __name__ == "__main__":
    logging.basicConfig()
    server.startReciever(ColorDetectionReceiver)
