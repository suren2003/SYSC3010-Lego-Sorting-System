"""
conveyorBeltTest.py

Tests the hardware and software functionality of the conveyor belt and attached ultrasonic sensor
"""
import unittest
import sys

# setting path
sys.path.append('../')

from conveyorBelt import conveyorBelt
from time import sleep
from io import StringIO

class TestConveyorBelt(unittest.TestCase):
    def test_start_conveyor_belt(self):
        """
        Test that the belt will start (viually verify) and assert that internal variable motor_state is TRUE
        """
        belt.startConveyorBelt()
        self.assertEqual(belt.getState(), True)
        sleep(1)

    def test_stop_conveyor_belt(self):
        """
        Test that the belt will stop (viually verify) and assert that internal variable motor_state is FALSE
        """
        belt.stopConveyorBelt()
        self.assertEqual(belt.getState(), False)
        sleep(1)

    def test_ultrasonic_in_range(self):
        """
        Test that the ultrasonic sensor detects when a piece is in front of it.
        Do this by starting conveyor belt, and automatically stopping it when piece is in range.
        Assert object_detected() returns TRUE is true after belt is stopped.
        """
        # Lots of print statements, redirect to hide them as not necessary
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()
        while not ultrasonic.object_detected():
            belt.runConveyorBelt()
            sleep(1)
        belt.stopConveyorBelt()
        sys.stdout = old_stdout
        self.assertEqual(ultrasonic.object_detected(), True)

if __name__ == '__main__':
    belt = conveyorBelt.conveyorBeltMotor(21) # GPIO pin connected to belt
    ultrasonic = conveyorBelt.ultrasonicSensor(26, 20, 0.06) # GPIO pins connected to sensor and threshold for object detection
    unittest.main()