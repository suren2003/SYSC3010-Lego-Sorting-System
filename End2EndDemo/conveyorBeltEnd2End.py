"""
conveyorBeltEnd2End.py

Tests the functionality of inter-RPI communication.

This will test that the conveyorBelt can receive requests from other RPis:
It can receieve the following:
1) StartMovingBelt message from cameraRPi and LazySuzanRPi
2) updateConfig message from cameraRPi
"""

import unittest
import sys
import logging

from io import StringIO

# adding root directory of repo to PATH
sys.path.append('../')

from conveyorBelt import conveyorBelt
from grpcComms import server
import time
import grpc
from grpcComms import messages_pb2
from grpcComms import messages_pb2_grpc
from google.protobuf import empty_pb2

# Global defines
# Used irrespective of the test case, so more
# effecient to define globally. As well,
# as a test driver, global defines are "ok"
beltGRPC = conveyorBelt.beltGRPC

class conveyorBeltEnd2End(unittest.TestCase):
    def test_start_analyzing_lego(self):
        """
        Tests the startAnalyzingLego use case

        Prerequisite: cameraRPi ready to send message
        """
        # Create the server object (for receiving requests)
        # Server is run aysnchronously (i.e. as its own thread)
        beltGRPC.setCameraIP(cameraIP)
        if cameraIP == "localhost":
            print("conveyorBeltTester: skipping startAnalyzingLego test")
            return
        
        timeout = 15

        print("Test: test startAnalyzingLego use case")
        print("Server will block for " + str(timeout)  + "s to receive requests")
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()

        # Server blocks as we are receiving requests from another pi
        beltReceiver = conveyorBelt.conveyorBeltReceiver
        server.startReciever(beltReceiver, timeout=timeout, name="conveyorBeltRPi")

        sys.stdout = old_stdout
        self.assertIn("conveyorBeltRPi: Received request to start the conveyor belt...", temp_stdout.getvalue())
        self.assertIn("conveyorBeltRPi: Telling CameraRPi to take a picture of the lego piece...", temp_stdout.getvalue())
        self.assertIn("conveyorBeltRPi: message sent.", temp_stdout.getvalue())

    def test_send_requests(self):
        """
        Test the conveyorBelt's ability to send requests
        Server (i.e. cameraRPi) are replicated locally for simulation.
        """
        beltGRPC.setCameraIP("localhost")

        beltReceiver = conveyorBelt.conveyorBeltReceiver
        server.startReciever(beltReceiver, timeout=0, name="conveyorBeltRPi")

        print("Test: test send a TakePhoto")
        time.sleep(1)
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()
        beltGRPC.sendTakePhoto()
        time.sleep(1) # give time for packet to traverse
        sys.stdout = old_stdout
        self.assertIn("conveyorBeltRPi: stub for TakePhoto", temp_stdout.getvalue())
        print("Test Passed!")

        print("Test: test send errorOccured")
        time.sleep(1)
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()
        beltGRPC.sendErrorOccurred("TEST ERROR MESSAGE")
        time.sleep(1) # give time for packet to traverse
        sys.stdout = old_stdout
        self.assertIn("conveyorBeltRPi: stub for ErrorOccured", temp_stdout.getvalue())
        print("Test Passed!")

        # cleanup
        server.server.stop(None) # grace period = None

    def test_receive_requests(self):
        """
        Test that the conveyorBelt can properly receieve messages. It can get:
        1) StartMovingBelt
        2) updateConfig
        These are locally run tests, so no dependancies on external pi
        """
        beltGRPC.setCameraIP("localhost")
        
        beltReceiver = conveyorBelt.conveyorBeltReceiver
        server.startReciever(beltReceiver, timeout=0, name="conveyorBeltRPi")

        # Test 1: StartMovingBelt
        print("Test: test that conveyorBelt can receive a StartMovingBelt request")
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()
        with grpc.insecure_channel("%s:%s" % ('localhost', "50051")) as channel:
            stub = messages_pb2_grpc.grpcCommsStub(channel)
            response = stub.StartMovingBelt(empty_pb2.Empty())
        time.sleep(2)
        sys.stdout = old_stdout
        self.assertIn("conveyorBeltRPi: Received request to start the conveyor belt...", temp_stdout.getvalue())
        print("Test Passed!")

        # Test 2: updateConfig
        print("Test: test that conveyorBelt can receive a updateConfig request")
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()
        with grpc.insecure_channel("%s:%s" % ('localhost', "50051")) as channel:
            stub = messages_pb2_grpc.grpcCommsStub(channel)
            response = stub.UpdateConfig(empty_pb2.Empty())
        time.sleep(2)
        sys.stdout = old_stdout
        self.assertIn("conveyorBeltRPi: received updateConfig request...", temp_stdout.getvalue())
        print("Test Passed!")
        
        # cleanup
        server.server.stop(None) # grace period = None

if __name__ == "__main__":
    logging.basicConfig()
    logging.info("Start")

    cameraIP = "172.17.163.181"

    print("cameraIP: " + cameraIP)
    beltGRPC.setCameraIP(cameraIP)

    unittest.main()

    print("conveyorBeltTester: stopping the server")
    server.server.stop(None) # grace period = None
    logging.info("Finished")