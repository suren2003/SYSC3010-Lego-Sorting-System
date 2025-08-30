'''
FirebaseEnd2End.py

Tests the functionality of Firebase End2End Communication
'''

import unittest
import sys
import socket

from io import StringIO

# adding root directory of repo to PATH
sys.path.append('../')

from Firebase import FirebaseAPI

class FirebaseEnd2End(unittest.TestCase):
    def test_write_and_grab_ip(self):
        '''
        Tests that we can push an IP to Firebase
        and read it
        '''
        testRPiName = "testName"

        # Write IP to firebase
        FirebaseAPI.writeIP(testRPiName)

        # Pull the IP form firebase
        firebaseIP = FirebaseAPI.grabIP(testRPiName)

        # Grab my real-time IP
        hostname = socket.gethostname()
        myIP = socket.gethostbyname(hostname)
        
        # Remove the IP from firebase
        FirebaseAPI.removeIP(testRPiName)

        # Check that the right IP was grabbed
        self.assertEqual(myIP, firebaseIP)

if __name__ == '__main__':
    print("Running tests for Firebase End2End Demo")
    unittest.main()