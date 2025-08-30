###
# ServoMotor.py
#
# API/Interface into the servo motor attached to the
# Lazy Susan.
#
# Author: Karran Dhillon 101229275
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

import pigpio

from time import sleep
from collections import OrderedDict

class LazySusanServo:
    def __init__(self, pwm_pin, bin_layout=OrderedDict()):
        '''
        Constructor for a LazySusanSsrvo object

        @param pwm_pin the PWM pin for the servo motor connected to the PI.
               make sure this is the pin number, not GPIO number.

        @param bin_layout matrix of the assorted bin layout (optional parameter)

        Make sure the pigpiod dameon is running (sudo pigpiod)
        '''
        self.motor = pigpio.pi()
        
        # Bin layout is a dictionary:
        # key: is the principal angle of the bin on the Susan (in degrees)
        # value: colour of bin at the given angle
        if bin_layout: 
            self.bin_layout = bin_layout
        else:
            # Assume the default bin layout
            self.bin_layout = OrderedDict({
                0:   Colour.green,
                45:  Colour.red,
                135: Colour.orange,
                180: Colour.yellow
            })

        self.curr_pos = 15 # represents the current angle of the disk, relative to when initialized
        self.num_bins = len(self.bin_layout)
        self.pwm_pin = pwm_pin

        self._setAngle(0) # Starts running PWM on the pin and sets it to the 0 position

    def setBinLayout(self, bin_layout):
        '''
        Lets the caller allocate/set the bin layout for the susan;

        Application: when updateConfig issued
        @param bin_layout layout of the bins
        '''
        self.bin_layout = bin_layout

    def setBin(self, index, bin):
        '''
        Lets the caller set a specific bin, not change the entire layout

        @param index the specific index in bin_layout to change
               (a specific string)
        @param bin the what the bin should be allocated to
        '''
        if index < 0 or index > 180:
            raise RuntimeError("Angle is too large or small! Must be: 0<=index<180")
        if index not in self.bin_layout.keys(): # must be equally spaced!
            raise RuntimeError("Angle not already in map, cannot set") 
        if bin in self.bin_layout.values():
            raise RuntimeError("Bin colour is already in the layout!")

        self.bin_layout[index] = bin
    
    def setNumBins(self, index, bin):
        '''
        Lets the caller set a specific bin, not change the entire layout

        @param index the specific index in bin_layout to change
               (a specific string)
        @param bin the what the bin should be allocated to
        '''
        if index < 0 or index >= 360:
            raise RuntimeError("Angle is too large or small! Must be: 0<=index<360") 
        self.bin_layout[index] = bin
    
    def moveToColour(self, colour):
        '''
        Move the bin of colour, bin, to the north position (i.e. under the conveyor belt)

        @param colour of the bin to be moved (use a CommonEnums.Colour object)

        @return returns true if the move was successfull, false otherwise
        '''
        # find the bin
        angle = [key for key, val in self.bin_layout.items() if val == colour]
        if angle:
            print("LazySusan: Moving to " + str(colour.name) + " at " + str(angle[0]))
            self.moveToBin(angle[0])
            return True
        return False

    def moveToBin(self, angle):
        '''
        Move the bin at angle, angle, to the north position (i.e. under the conveyor belt).
        Throws an exception if it fails. Note: angle is the BASE angle (when susan initially started)

        @param angle position of the bin (east, west, south, north) to be moved north
        '''
        if angle == self.curr_pos:
            return # already done
        if angle > 180 or angle < 0: 
            raise RuntimeError("Angle is too large! Must be positive and less than 180")

        self._setAngle(angle)
        self.curr_pos = angle

    def _setAngle(self, angle):
        '''
        Helper function that moves the motor to the desired angle
        in degrees.

        @param angle (within 0 to 180) to turn the servo to

        Calibration data:
        FULL LEFT: pwm.ChangeDutyCycle(2) 2% duty on 50Hz
        MIDDLE: pwm.ChangeDutyCycle(7)
        FULL RIGHT: pwm.ChangeDutyCyle(12) (180 degrees)
        ####
        '''
        if angle < 0 or angle > 180:
            raise RuntimeError("Cannot set angle! " + str(angle) + " not within 0-180")
        
        target_angle = angle

        step = 1 # how fast it will move at each increment
        delay = 0.01 # delay between each increment (10ms)

        if target_angle < self.curr_pos: # target angle is backwards, go back
            step = -step

        # To decrease the speed of the motors movement
        # incrementally change the Duty cycle till its at the desired
        for intermediate_angle in range(self.curr_pos, target_angle + step, step):
            duty_cycle = self._calculateDutyCycle(intermediate_angle)
            pw         = self._calculatePulseWidth(duty_cycle)
            self.motor.set_servo_pulsewidth(self.pwm_pin, pw)
            sleep(delay)  # Pause to slow down the movement

    def _calculateDutyCycle(self, angle):
        '''
        Based on the angle (in degrees), calculates the corresponding duty cycle

        @param angle the angle in degrees required
        
        @return the duty cycle to turn to that angle
        '''
        return (1. / 18.)*(angle) + 2 # Algorithm to calculate the duty cycle for the desired angle
    
    def _calculatePulseWidth(self, dutyCycle):
        '''
        Based on the input duty cylce, calculate the width of the HIGH pulse

        @param dutyCycle the duty cycle required

        @return returns the PW high width in miliseconds
        '''
        if (dutyCycle <= 2.5): # minimum pulse width allowed is 500ms
            return 500

        return 20 * (float(dutyCycle) / 100.) * 1000 # T * duty_cycle (as decimal)
    
    def convert_str_dict_to_enum_dict(self, str_dict):
        '''
        Convert a bin config struct of form:
        {0: 'red', 1: 'blue', 2: 'green', 3: 'misc'}

        to:
        {0: Colour.red, 45: Colour.blue, 135: Colour.green, 180: Colour.misc}

        @param str_dict dictionary of the bin colours as strings

        @return dictionary in enum format
        '''
        bin_angles = [0, 45, 135, 180]
        new_dict = {}
        for bin_num, colour in str_dict.items():
            new_dict[bin_angles[bin_num]] = Colour[colour]

        return new_dict


"""
The following class is used solely as an API for sending
servo-specific messages over RPC.

In this case, the LazySusanRPi acts as the client
"""
class gRPCServo:
    def __init__(self, conveyorIP, cameraIP):
        '''
        Instantiates the client class for sending gRPC requests
        '''
        self.conveyorIP = conveyorIP
        self.cameraIP = cameraIP
        self.port = "50051" # All servers listen on the same port

    def sendStartMovingBelt(self) -> bool:
        '''
        API to send a request to the conveyor belt to start moving.

        No additional data except message type itself is sent.
        '''
        print("lazySusanRPi: Telling conveyor belt to start moving its belt")
        with grpc.insecure_channel("%s:%s" % (self.conveyorIP,self.port)) as channel:
            stub = messages_pb2_grpc.grpcCommsStub(channel)
            response = stub.StartMovingBelt(empty_pb2.Empty())
        # our RPCs all have empty responses
        print("lazySusanRPi: message sent.")
        return True

    def sendErrorOccurred(self, errorMsg: str) -> bool:
        '''
        API to send a request to the GUI (i.e. cameraRPi) that an error occured.
        '''
        print("lazySusanRPi: Telling cameraRPi that an error")

        # 50052 is the hard-coded port for the GUI which sits on the cameraRPi
        with grpc.insecure_channel("%s:%s" % (self.cameraIP, "50052")) as channel:
            stub = messages_pb2_grpc.grpcCommsStub(channel)
            response = stub.ErrorOccured(messages_pb2.error(errorMessage=errorMsg))
        # our RPCs all have empty responses
        print("lazySusanRPi: message sent.")
        return True
    
    def setConveyorIP(self, ip):
        self.conveyorIP = ip

    def setCameraIP(self, ip):
        self.cameraIP = ip

class LazySusanReceiver(messages_pb2_grpc.grpcCommsServicer):
    def RotateToBin(self, request, context):
        '''
        Asynchronously received a rotate to bin request
        '''
        print("LazySusanRPi: received request to rotate to bin %s" % request.colour)
        # Find colour in CommonEnums
        colour_enum = None
        for colour in (Colour):
            if request.colour.lower() == str(colour.name):
                colour_enum = colour
                break
        
        if not colour_enum: # Camera sent an invalid colour (i.e. not in ColourEnums)
            susanGRPC.sendErrorOccurred("Error: Servo Motor received an invalid colour (not in ColourEnums)")
            raise RuntimeError("Error: Servo Motor received an invalid colour (not in ColourEnums)") # gRPC will broadcast

        servo.moveToColour(colour_enum) # Will throw an error if the colour is not in the current layout
        sleep(2) # Moving to bin has a bit of a delay. Small sleep to gurantee motor reaches in worst case
        # Servo Motor moved to desired positon, now send a start belt message
        susanGRPC.sendStartMovingBelt()
        sleep(1)
        susanGRPC.sendStartMovingBelt()

        return empty_pb2.Empty()
    
    def UpdateConfig(self, request, context):
        '''
        Asynchronously receieved a update config request
        '''
        print("LazySusanRPi: received updateConfig request")
        sleep(2) # Give time for the configuration change to populate on Firebase
        # Pull the updated bin configurations from firebase
        new_bin_configs = FirebaseAPI.getBinConfigs()
        new_bin_configs = servo.convert_str_dict_to_enum_dict(new_bin_configs)

        servo.setBinLayout(new_bin_configs)
        print("lazySusanRPi: updated the bin configuration, new layout:\n", new_bin_configs)
        return empty_pb2.Empty()
    
    def StartMovingBelt(self, request, context):
        '''
        Asynchronously receieved a update config request. Stub for testing.
        Should not receive these requests
        '''
        print("LazySusanRPi: stub for StartMovingBelt")
        return empty_pb2.Empty()
    
    def ErrorOccured(self, request, context):
        '''
        Asynchronously receieved a update config request. Stub for testing.
        Should not receive these requests
        '''
        print("LazySusanRPi: stub for ErrorOccured")
        print("Error Message: " + request.errorMessage)
        return empty_pb2.Empty()

if __name__ == '__main__':
    susanReceiver = LazySusanReceiver()
    susanGRPC     = gRPCServo(FirebaseAPI.grabIP("conveyorBeltRPi"), FirebaseAPI.grabIP("cameraRPi"))

    # Create the connection to the servo
    print("LazySusan: Initializing the servo (watch out! It may move)")
    servo = LazySusanServo(12) # On GPIO pin 12

    # Initially when the servo starts, pull the current config
    print("LazySusan: Pulling the current configurations from Firebase before starting")
    susanReceiver.UpdateConfig([], [])
    
    # Spin up the server (blocking, will run indefinetly and respond accordingly)
    print("LazySusan: Spinnig up the server; blocks until done")
    server.startReciever(LazySusanReceiver, name="LazySusanRPi")

# Instead of using global defines, use this instead.
# Note: the LazySusanReceiver (the server) cannot have an __init__ as it runs
# asynchronous to the main threads. Meaning, it cannot access the LazySusanServo
# class without having a global instance defined
elif __name__ != '__main__':
    servo = LazySusanServo(12) # On GPIO pin 12
    susanGRPC = gRPCServo('localhost', 'localhost')