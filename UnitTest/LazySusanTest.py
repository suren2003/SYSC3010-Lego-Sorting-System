'''
LazySusanTest.py

Tests the functionality of the servo motor on the lazy susan

Preconditions:
- In virtual environment
- pigpiod process running (if not: try sudo pigpiod to start)
    - to check: ps -aux | grep pigpiod (pigpiod task under root should show up)
'''
import unittest
import sys

# setting path
sys.path.append('../')

from LazySusan import ServoMotor
from Common.CommonEnums import *
from time import sleep
from Firebase import FirebaseAPI

class TestLazySusanServo(unittest.TestCase):
    def test_set_bin_layout(self):
        """
        Test that a bin layout can be set and seen (test getters/setters)
        """
        test_dict = {
            0:   Colour.green,
            45:  Colour.red,
            135: Colour.orange,
            180: Colour.yellow
        }
        print("LazySusanTest: testing that a certain bin layout can be set (SW test)")
        servo.setBinLayout(test_dict)
        self.assertEqual(servo.bin_layout, test_dict)
        self.assertEqual(servo.num_bins, len(test_dict))
        print("LazySusanTest: test passed!")

    def test_set_bin(self):
        """
        Exercise setting specific bin corner cases
        """
        test_dict = {
            0:   Colour.green,
            45:  Colour.red,
            135: Colour.orange,
            180: Colour.yellow
        }
        print("LazySusanTest: test setting bins at specific angles, with error cases!")
        servo.setBinLayout(test_dict)

        with self.assertRaises(RuntimeError):
            servo.setBin(15, Colour.red)
        with self.assertRaises(RuntimeError):
            servo.setBin(0, Colour.red)
        with self.assertRaises(RuntimeError):
            servo.setBin(360, Colour.red)

        servo.setBin(45, Colour.blue)
        self.assertEqual(Colour.blue, servo.bin_layout[45])
        print("LazySusanTest: test passed!")

    def test_move_to_bin(self):
        """
        Test that the servo from a SW + HW perspective is able
        to rotate to the desired angle. Note:
        the angle is the principle angle from the initial position of the 
        servo. So if I do 180; the bin west will be north
        """
        test_dict = {
            0:   Colour.green,
            45:  Colour.red,
            135: Colour.orange,
            180: Colour.yellow
        }
        print("LazySusanTest: test servo's ability to turn to specific bin colours")
        servo.setBinLayout(test_dict)

        # Test case 1: orange (135)
        print("LazySusanTest: servo moving to orange (135)")
        servo.moveToColour(Colour.orange)
        self.assertEqual(servo.curr_pos, 135)
        sleep(3)

        # Test case 2: red (45)
        print("LazySusanTest: servo moving to red (45)")
        servo.moveToColour(Colour.red)
        self.assertEqual(servo.curr_pos, 45)
        sleep(3)

        # Test case 3: yellow (180)
        print("LazySusanTest: servo moving to yellow (180)")
        servo.moveToColour(Colour.yellow)
        self.assertEqual(servo.curr_pos, 180)
        sleep(3)

        # Test case 4: green (0)
        print("LazySusanTest: servo moving to green (0)")
        servo.moveToColour(Colour.green)
        self.assertEqual(servo.curr_pos, 0)
        sleep(3)
        print("LazySusanTest: test passed!")

    def test_get_configs(self):
        """
        Test that bin configuration in Firebase can be pulled
        and the new config can be updated on the belt
        """
        # Push a fixed set of bin configs to Firebase for unit testing
        print("LazySusanTest: testing updateConfig works (using Firebase)")
        curr_configs = FirebaseAPI.getBinConfigs()

        new_configs = curr_configs.copy()
        new_configs[0] = 'red'
        new_configs[1] = 'blue'
        new_configs[2] = 'green'
        new_configs[3] = 'misc'
        FirebaseAPI.updateBinConfigs(new_configs)

        # Pull the new bin configuration (just set) and update Lazy Susan
        bin_configs = FirebaseAPI.getBinConfigs()
        bin_configs = servo.convert_str_dict_to_enum_dict(bin_configs)

        servo.setBinLayout(bin_configs)
        self.assertEqual(servo.bin_layout, bin_configs)

        # Test that it can move to a specifc bin based on updated configurations
        print("LazySusanTest: based on updated configs in firebase, Lazy Susan moving to 'misc' bin (180)")
        servo.moveToColour(Colour.misc)
        sleep(3)
        self.assertEqual(servo.curr_pos, 180) # current position
        print("LazySusanTest: test passed!")

        # Restore previous bin configs
        FirebaseAPI.updateBinConfigs(curr_configs)

if __name__ == '__main__':
    print("LazySusanTest: Running Unit Testing for Lazy Susan")
    print("LazySusanTest: Initializing servo (watch out! it'll move)")
    servo = ServoMotor.LazySusanServo(12) # On GPIO pin 12
    sleep(3)
    print("LazySusanTest: starting the tests")
    unittest.main()