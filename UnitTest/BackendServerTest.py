'''
BackendServerTest.py

Tests the functionality of the server API endpoints
'''
import unittest
import sys
import os

# setting path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../GUI")))

import api_client

BASE_URL = "http://127.0.0.1:5000"

# Helper function to clear inventory and logs tables
def clear_tables():
    print("[clear_tables] Clearing tables before running tests")
    response_inventory = api_client.clean_inventory()
    assert response_inventory.status_code == 200, "Failed to clear inventory table"

    response_logs = api_client.clean_logs()
    assert response_logs.status_code == 200, "Failed to clear logs table"

class TestServerAPI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        clear_tables()

    def test_add_inventory(self):
        """
        Test POST method - Add inventory item
        """
        print("[test_add_inventory] ----- Running test_add_inventory -----")
        content = "red"
        max_count = 10

        print(f"[test_add_inventory] Adding inventory item: {content} with max count: {max_count}")

        response = api_client.add_inventory_item(content, max_count)
        print(f"[test_add_inventory] Response: {response.json()}")
        self.assertEqual(response.status_code, 201, "Failed to add inventory item")

    def test_get_inventory(self):
        """
        Test GET method - Get all inventory items
        """
        print("[test_get_inventory] ----- Running test_get_inventory -----")
        
        # Ensure the item exists before getting
        content = "blue"
        max_count = 10
        api_client.add_inventory_item(content, max_count)

        response = api_client.get_inventory()
        print(f"[test_get_inventory] Response: {response.json()}")
        self.assertEqual(response.status_code, 200, "Failed to get inventory items")

    def test_increment_inventory(self):
        """
        Test PUT method - Increment inventory count by 1
        """
        print("[test_increment_inventory] ----- Running test_increment_inventory -----")
        
        # Ensure the item exists before incrementing
        content = "green"
        max_count = 10
        api_client.add_inventory_item(content, max_count)

        response = api_client.update_inventory_item(content)
        print(f"[test_increment_inventory] Response: {response.json()}")
        self.assertEqual(response.status_code, 200, f"Failed to increment inventory for item {content}")

    def test_delete_all_inventory(self):
        """
        Test DELETE method - Clean all inventory items
        """
        print("[test_delete_all_inventory] ----- Running test_delete_all_inventory -----")
        response = api_client.clean_inventory()
        print(f"[test_delete_all_inventory] Response: {response.json()}")
        self.assertEqual(response.status_code, 200, "Failed to delete all inventory items")

        # Get the updated inventory and print it after DELETE
        self.test_get_inventory()

    def test_add_log(self):
        """
        Test POST method - Add log entry
        """
        print("[test_add_log] ----- Running test_add_log -----")
        log_message = "Testing Add Log"
        print(f"[test_add_log] Adding log entry: {log_message}")

        response = api_client.add_log(log_message)
        print(f"[test_add_log] Response: {response.json()}")
        self.assertEqual(response.status_code, 201, "Failed to add log entry")

    def test_get_logs(self):
        """
        Test GET method - Get all log entries
        """
        print("[test_get_logs] ----- Running test_get_logs -----")
        
        # Ensure a log entry exists before getting
        log_message = "Test Entry for Get Logs"
        api_client.add_log(log_message)

        response = api_client.get_logs()
        print(f"[test_get_logs] Response: {response.json()}")
        self.assertEqual(response.status_code, 200, "Failed to get log entries")

    def test_delete_all_logs(self):
        """
        Test DELETE method - Clean all log entries
        """
        print("[test_delete_all_logs] ----- Running test_delete_all_logs -----")
        response = api_client.clean_logs()
        print(f"[test_delete_all_logs] Response: {response.json()}")
        self.assertEqual(response.status_code, 200, "Failed to delete all log entries")

        # Get the updated logs and print it after DELETE
        self.test_get_logs()

if __name__ == '__main__':
    unittest.main()