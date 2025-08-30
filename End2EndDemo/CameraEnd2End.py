"""
CameraEnd2End.py

This module contains end-to-end tests for the Camera system, including the gRPC server and messaging functionality.
It tests the integration of the `ColorDetectionReceiver` and the `sendRotateToBin` function to ensure proper communication
and functionality for LEGO color detection and lazy Susan rotation.

Dependencies:
- unittest: For creating and running test cases.
- grpc: For gRPC communication.
- Camera.messaging: For sending rotation commands to the lazy Susan.
- Camera.receiver: For handling gRPC requests related to LEGO color detection.

Classes:
- CameraEnd2End: A unittest.TestCase class that contains end-to-end test cases for the Camera system.

Functions:
- test_start_analyzing_lego: Tests the `startAnalyzingLego` use case by simulating gRPC communication.
"""

import unittest
import sys
import logging
import time
from io import StringIO
import grpc

# Add root directory of repo to PATH
sys.path.append('../')

from grpcComms import server
from grpcComms import messages_pb2
from grpcComms import messages_pb2_grpc
from google.protobuf import empty_pb2
from Camera.messaging import sendRotateToBin, setConveyorIP
from Camera.receiver import ColorDetectionReceiver

class CameraEnd2End(unittest.TestCase):
    """
    A unittest.TestCase class that contains end-to-end test cases for the Camera system.
    """

    def test_start_analyzing_lego(self):
        """
        Tests the startAnalyzingLego use case.

        This test starts the gRPC server (`ColorDetectionReceiver`) and simulates receiving messages
        from the ConveyorRPi. It verifies that the server correctly processes the request to capture
        an image and sends the appropriate rotation command.

        Prerequisite:
        - ConveyorRPi must be ready to send messages.

        Assertions:
        - Checks if the message "Received signal: LEGO piece is in frame. Capturing image..." is logged.
        - Checks if the message "sending the color green" is logged.

        Example:
        >>> unittest.main()
        """
        timeout = 15

        print("Test: StartAnalyzingLego use case")
        print(f"Server will block for {timeout}s to receive requests")

        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()
        print("passed stdout")

        # Start Camera Receiver (gRPC server)
        cameraReceiver = ColorDetectionReceiver
        server.startReciever(cameraReceiver, timeout=timeout, name="CameraRPi")

        sys.stdout = old_stdout

        # Check received messages
        self.assertIn("Received signal: LEGO piece is in frame. Capturing image...", temp_stdout.getvalue())
        print("Test 1 passed message gotten")
        self.assertIn("sending the color green", temp_stdout.getvalue())
        print("Test 2 passed message being sent")

if __name__ == '__main__':
    """
    Entry point for running the Camera End-to-End tests.

    Example:
    >>> python CameraEnd2End.py
    """
    logging.basicConfig()
    logging.info('Starting Camera End-to-End Test')

    # Run tests
    unittest.main()

    print("CameraTester: Stopping the server")
    server.server.stop(None)
    logging.info('Finished')
