# This module contains automated frontend tests for the LEGO Sorting Machine GUI using Selenium.
# It includes tests for verifying the functionality of the control panel, bin configuration, 
# system status updates, logs, charts, and the reset button. The tests interact with the web 
# interface, simulate user actions, and validate the backend configurations and system behavior.

import time
import unittest
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../Firebase")))
from FirebaseAPI import getConfigs, getSystemStatus

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../GUI")))
import api_client



class TestBinConfig(unittest.TestCase):
    def setUp(self):
        options = webdriver.FirefoxOptions()
        # options.add_argument("--headless")  # Run in headless mode
        self.driver = webdriver.Firefox(options=options)
        print("Opening the URL...")
        self.driver.get("http://172.17.154.216:3000")  # Replace with the IP address of your Raspberry Pi and the correct port
        print("URL opened successfully.")

    def tearDown(self):
        self.driver.quit()

    # This test verifies the functionality of the control panel. 
    # Ensures that selected configurations are correctly saved in Firebase.
    # Ensures that the start and stop buttons work as expected.
    def test_control_panel(self):
        driver = self.driver

        # Wait for the page to load completely
        print("Waiting for the page to load completely...")
        WebDriverWait(driver, 20).until(  # Increased wait time to 20 seconds
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        print("Page loaded.")

        # List of all available colors
        all_colors = ["red", "blue", "green", "yellow", "orange", "purple", "misc"]

        # Randomly pick 4 different colors
        colors = random.sample(all_colors, 4)
        print(f"Selected colors: {colors}")
        time.sleep(1)

        # Select the randomly picked colors for the bins
        for i, color in enumerate(colors):
            print(f"Selecting color {color} for bin {i}...")
            select_element = Select(driver.find_element(By.XPATH, f"(//select)[{i + 1}]"))
            select_element.select_by_visible_text(color)

        # Wait for the start button to be present and then click it
        print("Waiting for the start button to be present...")
        start_button = WebDriverWait(driver, 20).until(  # Increased wait time to 20 seconds
            EC.presence_of_element_located((By.XPATH, "//button[contains(text(), 'Start')]"))
        )
        print("Clicking the start button...")
        start_button.click()
        time.sleep(1)

        # Wait for the system status to be updated
        print("Waiting for the system status to be updated...")
        WebDriverWait(driver, 30).until(  # Increased wait time to 30 seconds
            EC.text_to_be_present_in_element((By.XPATH, "//button[contains(text(), 'Update')]"), "Update")
        )

        # Verify the bin configurations in Firebase
        print("Verifying bin configurations in Firebase...")
        configs = getConfigs()
        print("Configs received from Firebase:", configs)  # Debug logging
        for i, color in enumerate(colors):
            self.assertEqual(configs["binConfigs"][f"bin{i}"], color)

        # Verify the system is running
        print("Verifying the system status...")
        system_status = getSystemStatus()
        self.assertEqual(system_status, 1)

        time.sleep(1)
        # Wait for the stop button to be present and then click it
        print("Waiting for the stop button to be present...")
        stop_button = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//button[contains(text(), 'Stop System')]"))
        )
        print("Clicking the stop button...")
        stop_button.click()
        time.sleep(1)

        # Wait for the system status to be updated to stopped
        print("Waiting for the system status to be updated to stopped...")
        WebDriverWait(driver, 30).until(
            EC.text_to_be_present_in_element((By.XPATH, "//button[contains(text(), 'Start')]"), "Start")
        )

        # Verify the system is not running
        print("Verifying the system status is off...")
        system_status = getSystemStatus()
        self.assertEqual(system_status, 0)

    # This test will need manual verification of the chart and logs.
    # This test will randomly select 4 colours and start the system.
    # It will then randomly start incrementing the inventory count of a colour.
    # Viewer must verify that the chart and logs are correctly updating.
    # It will add a misc item to the inventory, viewer needs to verify this as well.
    # Finally, it will press the reset button, and the viewer must verify chart and logs are reset.
    def test_chart_logs_reset(self):
        driver = self.driver

        # Wait for the page to load completely
        print("Waiting for the page to load completely...")
        WebDriverWait(driver, 20).until(  # Increased wait time to 20 seconds
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        print("Page loaded.")

        # List of all available colors
        all_colors = ["red", "blue", "green", "yellow", "orange", "purple"]

        # Randomly pick 4 different colors
        colors = random.sample(all_colors, 4)
        print(f"Selected colors: {colors}")
        time.sleep(1)

        # Select the randomly picked colors for the bins
        for i, color in enumerate(colors):
            print(f"Selecting color {color} for bin {i}...")
            select_element = Select(driver.find_element(By.XPATH, f"(//select)[{i + 1}]"))
            select_element.select_by_visible_text(color)

        # Wait for the start button to be present and then click it
        print("Waiting for the start button to be present...")
        start_button = WebDriverWait(driver, 20).until(  # Increased wait time to 20 seconds
            EC.presence_of_element_located((By.XPATH, "//button[contains(text(), 'Start')]"))
        )
        print("Clicking the start button...")
        start_button.click()
        time.sleep(1)

        # Wait for the system status to be updated
        print("Waiting for the system status to be updated...")
        WebDriverWait(driver, 30).until(  # Increased wait time to 30 seconds
            EC.text_to_be_present_in_element((By.XPATH, "//button[contains(text(), 'Update')]"), "Update")
        )

        # populate the inventory
        for i in range(10):
            color = random.sample(colors, 1)    # grab 1 colour to increment
            api_client.update_inventory_item(color[0])
            time.sleep(3)
        time.sleep(15)

        api_client.add_inventory_item("misc", 100, 5)
        time.sleep(10)

        # Find reset button
        reset_button = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//button[contains(text(), 'Reset Count and Logs')]"))
        )
        #press reset
        reset_button.click()
        time.sleep(10)

        # Wait for the stop button to be present and then click it
        print("Waiting for the stop button to be present...")
        stop_button = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//button[contains(text(), 'Stop System')]"))
        )
        print("Clicking the stop button...")
        stop_button.click()
        time.sleep(1)


if __name__ == "__main__":
    unittest.main()