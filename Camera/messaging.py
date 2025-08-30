"""
messaging.py

This module handles communication with the lazy Susan system and the GUI using gRPC. It retrieves
the IP address of the lazy Susan Raspberry Pi from Firebase and sends commands to rotate the lazy Susan
to a specific bin based on the detected LEGO piece color. It also provides functionality to notify the GUI
of any errors that occur.

Dependencies:
- gRPC: For remote procedure calls.
- Firebase: For database access.
- Protocol Buffers: For message serialization.

Functions:
- sendRotateToBin: Sends a gRPC command to rotate the lazy Susan to a specific bin.
- sendErrorOccurred: Sends a gRPC command to notify the GUI of an error.
"""

from __future__ import print_function
import sys
import os

# Add the project root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import grpc
from grpcComms import server
from grpcComms import messages_pb2
from grpcComms import messages_pb2_grpc
from google.protobuf import empty_pb2

from Firebase.mydbconfig import config
import pyrebase

# Initialize Firebase
firebase = pyrebase.initialize_app(config)
db = firebase.database()

# Retrieve the IP address of the lazy Susan Raspberry Pi from Firebase
ipAddress = db.child("rpiIP").child("lazySusanRPi").get().val()
port = "50051"

def sendRotateToBin(colour):
    """
    Sends a gRPC command to the lazy Susan system to rotate to the bin corresponding to the given color.

    Parameters:
    - colour (str): The color of the LEGO piece, which determines the target bin.

    Example:
    >>> sendRotateToBin("red")
    Telling lazy susan to rotate to bin red
    message sent
    """
    print("Telling lazy susan to rotate to bin %s" % colour)
    with grpc.insecure_channel("%s:%s" % (ipAddress, port)) as channel:
        stub = messages_pb2_grpc.grpcCommsStub(channel)
        response = stub.RotateToBin(messages_pb2.pieceData(colour=colour))
    # Our RPCs all have empty responses
    print("message sent")

def sendErrorOccurred(self, errorMsg: str) -> bool:
    """
    Sends a gRPC command to notify the GUI of an error.

    Parameters:
    - errorMsg (str): The error message to be sent to the GUI.

    Returns:
    - bool: True if the message was sent successfully.

    Example:
    >>> sendErrorOccurred("Camera failed to detect color")
    CameraPi: Telling GUI that an error
    CameraPi: message sent.
    """
    print("CameraPi: Telling GUI that an error")

    # 50052 is the hard-coded port for the GUI which sits on the cameraRPi
    with grpc.insecure_channel("%s:%s" % (self.cameraIP, "50052")) as channel:
        stub = messages_pb2_grpc.grpcCommsStub(channel)
        response = stub.ErrorOccured(messages_pb2.error(errorMessage=errorMsg))
    # Our RPCs all have empty responses
    print("CameraPi: message sent.")
    return True

