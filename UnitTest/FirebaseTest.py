'''
FirebaseTest.py

Tests the functionality of pushing/pulling configs to the Firebase database.
'''
import unittest
import sys

# setting path
sys.path.append('../')
from Firebase import FirebaseAPI

class TestFirebaseAPI(unittest.TestCase):
    mockConfig = {
        "configs": {
                "binConfigs": {
                    "bin0": "red",
                    "bin1": "blue",
                    "bin2": "green",
                    "bin3": "misc"
                },
                "sortingMethod": "colour",
                "systemRunning": 0
            }
    }

    def setUp(self):
        """
        Test that the config database is updated
        """
        try:
            
            FirebaseAPI.updateConfigs(self.mockConfig)

        except Exception as e:
            self.fail(f"updateConfigs raised an exception: {e}")
    

    def test_updateConfigs(self):
        """
        Test that the config database is updated
        """
        try:
            
            FirebaseAPI.updateConfigs(self.mockConfig)

        except Exception as e:
            self.fail(f"updateConfigs raised an exception: {e}")
    
    def test_getConfigs(self):
        """
        Test that the config database is fetched
        """
        config = FirebaseAPI.getConfigs()
        self.assertIsNotNone(config)
        self.assertEqual(config, self.mockConfig["configs"])

    def test_getBinConfigs(self):
        """
        Test that the bin config database is fetched
        """
        binConfig = FirebaseAPI.getBinConfigs()
        self.assertIsNotNone(binConfig)
        for i, bin in enumerate(self.mockConfig["configs"]["binConfigs"].values()):
            self.assertEqual(binConfig[i], bin)

    def test_getSystemStatus(self):
        """
        Test that the system status is fetched
        """
        systemStatus = FirebaseAPI.getSystemStatus()
        self.assertEqual(systemStatus, self.mockConfig["configs"]["systemRunning"])

    def test_getSortingMethod(self):
        """
        Test that the sorting method is fetched
        """
        sortingMethod = FirebaseAPI.getSortingMethod()
        self.assertEqual(sortingMethod, self.mockConfig["configs"]["sortingMethod"])



if __name__ == '__main__':
    unittest.main()