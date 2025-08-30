"""
CameraUnitTest.py

This module contains unit tests for the Camera system, focusing on the functionality of the `LegoColorCamera` class
and its integration with the inventory management system. It tests the ability to detect LEGO piece colors and update
the inventory database accordingly.

Dependencies:
- unittest: For creating and running test cases.
- Camera.camera: For the `LegoColorCamera` class.
- GUI.api_client: For interacting with the inventory management system.

Classes:
- CameraUnitTest: A unittest.TestCase class that contains unit test cases for the Camera system.

Functions:
- test_database_update_color_count: Tests that the inventory count for a specific color is updated correctly.
- test_database_update_blue_color_count: Tests that the inventory count for the blue color is updated correctly.
- test_detect_color_red: Tests the color detection functionality for a red LEGO piece.
"""

import unittest
import sys
import logging
import time
from io import StringIO
import os

# Add the project root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from Camera.camera import LegoColorCamera
from GUI.api_client import update_inventory_item, get_inventory
import json

class CameraUnitTest(unittest.TestCase):
    """
    A unittest.TestCase class that contains unit test cases for the Camera system.
    """

    # Initialize the lego_cam at the class level so it's shared across tests
    lego_cam = LegoColorCamera()
    
    def test_database_update_color_count(self):
        """
        Tests that the inventory count for a specific color (red) is updated correctly.

        This test fetches the inventory before and after updating the count for the red color
        and verifies that the count has increased.

        Example:
        >>> unittest.main()
        """
        color = "red"
        
        # Fetch inventory before updating the count
        response = get_inventory()
        inventory = response.json()
        red_item_before = next((item for item in inventory if item['content'] == color), None)
        self.assertIsNotNone(red_item_before)
        count_before = red_item_before['count']

        # Update the inventory for red color
        update_inventory_item(color)

        # Fetch inventory again to check the count
        response = get_inventory()
        inventory = response.json()
        red_item_after = next((item for item in inventory if item['content'] == color), None)
        self.assertIsNotNone(red_item_after)
        count_after = red_item_after['count']

        self.assertGreater(count_after, count_before)

    def test_database_update_blue_color_count(self):
        """
        Tests that the inventory count for the blue color is updated correctly.

        This test fetches the inventory before and after updating the count for the blue color
        and verifies that the count has increased.

        Example:
        >>> unittest.main()
        """
        color = "blue"
        
        response = get_inventory()
        inventory = response.json()
        blue_item_before = next((item for item in inventory if item['content'] == color), None)
        self.assertIsNotNone(blue_item_before)
        count_before = blue_item_before['count']

        update_inventory_item(color)

        response = get_inventory()
        inventory = response.json()
        blue_item_after = next((item for item in inventory if item['content'] == color), None)
        self.assertIsNotNone(blue_item_after)
        count_after = blue_item_after['count']

        self.assertGreater(count_after, count_before)

    def test_detect_color_red(self):
        """
        Tests the color detection functionality for a red LEGO piece.

        This test uses the `process_image` method of the `LegoColorCamera` class to detect
        the color of a LEGO piece and verifies that the detected color is red.

        Example:
        >>> unittest.main()
        """
        detected_color = self.lego_cam.process_image()

        time.sleep(3) 
        self.assertEqual(detected_color, "red")
    

if __name__ == '__main__':

    logging.basicConfig()
    logging.info('Starting Camera Unit Test')

    # Run tests
    unittest.main()

    logging.info('Finished')
