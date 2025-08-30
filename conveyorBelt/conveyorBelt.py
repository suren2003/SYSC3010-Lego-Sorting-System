###
# conveyorBelt.py
#
# API/Interface for the conveyorBelt system, will handle messaging 
# and conveyorBelt and ultrasonic sensor functions
#
# Author: Abdullah Baseem 101220723
###

from __future__ import print_function

# setting path
import sys
sys.path.append('../')

from Firebase import FirebaseAPI
from Common.CommonEnums import *

import grpc
from grpcComms import messages_pb2
from grpcComms import messages_pb2_grpc
from google.protobuf import empty_pb2
from grpcComms import server

import RPi.GPIO as GPIO
from gpiozero import DistanceSensor

from time import sleep

GPIO.setmode(GPIO.BCM) # use BCM numbering

"""
ConveyorBeltMotor class that will contain all functions for the belt
"""
class conveyorBeltMotor:
    def __init__(self, belt_pin):
        """
        Constructor for a ConveyorBeltMotor object.

        @param belt_pin: the GPIO pin which the conveyor belt motor is connected to
        """
        self.belt_pin = belt_pin
        GPIO.setup(self.belt_pin, GPIO.OUT)
        self.motor_state = False # internal variable to track if the motor is running or not

    def getState(self) -> bool:
        """
        Get the state of the conveyor belt motor

        @returns True if the motor is running, False otherwise
        """
        return self.motor_state

    def startConveyorBelt(self):
        """
        Start the conveyor belt by providing power to the motor
        """
        GPIO.output(self.belt_pin, GPIO.HIGH)
        self.motor_state = True

    def stopConveyorBelt(self):
        """
        Stop the conveyor belt by removing power from the motor
        """
        GPIO.output(self.belt_pin, GPIO.LOW)
        self.motor_state = False

    def runConveyorBelt(self):
        """
        Run the conveyor belt indefinitely in small increments for precise control
        """
        self.startConveyorBelt()
        sleep(0.1)
        self.stopConveyorBelt()

    def __del__(self):
        """
        Destructor for a ConveyorBeltMotor object.
        """
        self.stopConveyorBelt() # stop the motor when the object is destroyed

"""
UltrasonicSensor class that will contain all functions for the ultrasonic sensor
"""    
class ultrasonicSensor:
    def __init__(self, echo_pin, trigger_pin, threshold):
        """
        Constructor for a ultrasonicSensor object.

        @param echo_pin: the GPIO pin which the ultrasonic sensor's echo pin is connected to
        @param trigger_pin: the GPIO pin which the ultrasonic sensor's trigger pin is connected to
        @param threshold: the max distance that the sensor will detect an object at
        """
        # create sensor object
        self.ultrasonic = DistanceSensor(echo=echo_pin, trigger=trigger_pin, threshold_distance=threshold)

    def object_detected(self) -> bool:
        """
        Check if an object is detected by the ultrasonic sensor
        @returns True if an object is within 6 cm of the ultrasonic sensor, False otherwise
        """
        return self.ultrasonic.in_range

"""
ConveyorBeltSender class that will send messages to cameraRPi through gRPC
"""
class conveyorBeltSender:
    def __init__(self, cameraIP):
        """
        Constructor to instantiate the client class for sending gRPC requests
        """
        self.cameraIP = FirebaseAPI.grabIP("cameraRPi") # grab cameraRPi IP from Firebase
        self.port = "50051" # default port for gRPC

    def sendTakePhoto(self) -> bool:
        """
        Send message to cameraRPi to take a picture (i.e. lego piece is in frame)
        """
        print("conveyorBeltRPi: Telling CameraRPi to take a picture of the lego piece")
        with grpc.insecure_channel("%s:%s" % (self.cameraIP,self.port)) as channel:
            stub = messages_pb2_grpc.grpcCommsStub(channel)
            response = stub.TakePhoto(messages_pb2.inFrame(inFrame=True))
        print("conveyorBeltRPi: message sent.")
        return True

    def sendErrorOccurred(self, errorMsg: str) -> bool:
        """
        Send error message to GUI (i.e. cameraRPi)
        """
        print("conveyorBeltRPi: Error occured, sending message to GUI (i.e. cameraRPi)")
        # 50052 is the hard-coded port for the GUI which sits on the cameraRPi
        with grpc.insecure_channel("%s:%s" % (self.cameraIP, "50052")) as channel:
            stub = messages_pb2_grpc.grpcCommsStub(channel)
            response = stub.ErrorOccured(messages_pb2.error(errorMessage=errorMsg))
        print("conveyorBeltRPi: message sent.")
        return True
    
    def setCameraIP(self, ip):
        self.cameraIP = ip

"""
ConveyorBeltReceiver class to receive messages and proceed accordingly
"""
class conveyorBeltReceiver(messages_pb2_grpc.grpcCommsServicer):
    def __init__(self):
        """
        Constructor for a conveyorBeltReceiver object.
        """
        # variable to check if the belt has ran before or not, initialize to False
        self.beltRan = False 

    def StartMovingBelt(self, request, context):
        """
        Asynchronously receieved a StartMovingBelt request.
        """
        print("conveyorBeltRPi: Received request to start the conveyor belt")
        if(not self.beltRan): # if first time belt is being started, must be from cameraRPi
            self.beltRan = True
            # Run conveyor belt in increments until piece is detected by ultrasonic sensor or timeout is reached
            timeout = 0
            while not ultrasonic.object_detected() or timeout < 10:
                belt.runConveyorBelt()
                sleep(1)
                timeout += 1
            belt.stopConveyorBelt()
            if timeout >= 10: # if timeout is reached, stop the belt and send error message
                beltGRPC.sendErrorOccurred("ConveyorBeltRPi: Timeout reached, no piece detected")
            else:
                beltGRPC.sendTakePhoto() # send take photo request to cameraRPi
        else: # second time belt is being ran, drop the piece into the bin
            belt.startConveyorBelt()
            sleep(1)
            belt.stopConveyorBelt()
            self.beltRan = False
        return empty_pb2.Empty()
    
    def UpdateConfig(self, request, context):
        """
        Asynchronously receieved an UpdateConfig request, reset the belt
        """
        print("conveyorBeltRPi: received updateConfig request")
        if (belt.getState() == True and not FirebaseAPI.getSystemStatus()):
            belt.stopConveyorBelt()
        return empty_pb2.Empty()
    
    def TakePhoto(self, request, context):
        """
        Asynchronously receieved a TakePhoto request. Stub for testing.
        Should not receive these requests
        """
        print("conveyorBeltRPi: stub for TakePhoto")
        return empty_pb2.Empty()
 
    def ErrorOccured(self, request, context):
        """
        Asynchronously receieved an ErrorOccured request. Stub for testing.
        Should not receive these requests
        """
        print("conveyorBeltRPi: stub for ErrorOccured")
        print("Error Message: " + request.errorMessage)
        return empty_pb2.Empty()

if __name__ == '__main__':
    beltReceiver = conveyorBeltReceiver()
    beltGRPC = conveyorBeltSender(FirebaseAPI.grabIP("cameraRPi"))
    belt = conveyorBeltMotor(21) # GPIO pin connected to belt
    ultrasonic = ultrasonicSensor(26, 20, 0.06) # GPIO pins connected to sensor and threshold for object detection
    server.startReciever(beltReceiver, name="conveyorBeltRPi")