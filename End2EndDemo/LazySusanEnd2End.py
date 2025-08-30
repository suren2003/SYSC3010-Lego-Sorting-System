'''
LazySusanEnd2End.py

Tests the functionality of inter-RPI communication.

This will test the Lazy Susan can receive requests from other RPis:
It can receieve the following:
1) rotateToBin message from cameraRPi
2) updateConfig message from GUI (via cameraRPi)
'''

import unittest
import sys
import logging

from io import StringIO

# adding root directory of repo to PATH
sys.path.append('../')

from LazySusan import ServoMotor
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
susanReceiver = ServoMotor.susanReceiver
susanGRPC     = ServoMotor.susanGRPC

class LazySusanEnd2End(unittest.TestCase):
    def test_start_analyzing_lego(self):
        '''
        Tests the startAnalyzingLego use case

        Prerequisite: conveyorRPi and CameraRPi ready to send message
        '''
        # Create the server object (for receiving requests)
        # Server is run aysnchronously (i.e. as its own thread)
        susanGRPC.setConveyorIP(conveyorIP)
        susanGRPC.setCameraIP(cameraIP)
        if conveyorIP == 'localhost' or cameraIP == 'localhost':
            print("LazySusanTester: skipping startAnalyzingLego test")
            return
        
        timeout = 15

        print("Test: test startAnalyzingLego use case")
        print("Server will block for " + str(timeout)  + "s to receive requests")
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()

        # Server blocks as we are receiving requests from another pi
        susanReceiver = ServoMotor.LazySusanReceiver
        server.startReciever(susanReceiver, timeout=timeout, name="LazySusanRPi")

        sys.stdout = old_stdout
        print("Messages received while blocking:")
        print(temp_stdout.getvalue())

        # Analzying received messages:
        # Server should have receieved:
        # 1) rotateToBin (and forward startConveyorBelt)
        self.assertIn("LazySusanRPi: received request to rotate to bin", temp_stdout.getvalue())
        self.assertIn("Telling conveyor belt to start moving its belt", temp_stdout.getvalue())

        # 2) updateConfig (for testing, it will send a errorOccurred as well)
        self.assertIn("received updateConfig request", temp_stdout.getvalue())
        self.assertIn("Telling cameraRPi that an error", temp_stdout.getvalue())

    def test_send_requests(self):
        '''
        Test the LazySusan's ability to send requests
        Server (i.e. conveyorRPi and cameraRPi) are replicated
        locally for simulation.
        '''
        susanGRPC.setCameraIP('localhost')
        susanGRPC.setConveyorIP('localhost')

        susanReceiver = ServoMotor.LazySusanReceiver
        server.startReciever(susanReceiver, timeout=0, name="LazySusanRPi")

        print("Test: test send a startMovingBelt")
        time.sleep(1)
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()
        susanGRPC.sendStartMovingBelt()
        time.sleep(1) # give time for packet to traverse
        sys.stdout = old_stdout
        self.assertIn("LazySusanRPi: stub for StartMovingBelt", temp_stdout.getvalue())
        print("Test Passed!")

        # cleanup
        server.server.stop(None) # grace period = None

    def test_receive_requests(self):
        '''
        Test that the Lazy Susan can properly receieve messages. It can get:
        1) rotateToBin
        2) updateConfig
        These are locally run tests, so no dependancies on external pi
        '''
        susanGRPC.setCameraIP('localhost')
        susanGRPC.setConveyorIP('localhost')
        
        susanReceiver = ServoMotor.LazySusanReceiver
        server.startReciever(susanReceiver, timeout=0, name="LazySusanRPi")

        # Test 1: rotateToBin
        print("Test: test that LazySusan can receive a rotateToBin request")
        old_stdout = sys.stdout
        sys.stdout = temp_stdout = StringIO()
        with grpc.insecure_channel("%s:%s" % ('localhost', "50051")) as channel:
            stub = messages_pb2_grpc.grpcCommsStub(channel)
            response = stub.RotateToBin(messages_pb2.pieceData(colour="green"))
        time.sleep(2)
        sys.stdout = old_stdout
        self.assertIn("received request to rotate to bin green", temp_stdout.getvalue())
        print("Test Passed!")
        
        # cleanup
        server.server.stop(None) # grace period = None

if __name__ == '__main__':
    logging.basicConfig()
    logging.info('Start')

    # Due to Carleton's firwall, we have to use the hard-coded
    # IP address and cannot use DNS lookup for the pi
    conveyorIP = '172.17.138.198'
    cameraIP   = '172.17.163.181'

    # Create the susan gRPC sender object
    print("ConveyorIP: " + conveyorIP)
    print("cameraIP:   " + cameraIP)
    susanGRPC.setCameraIP(cameraIP)
    susanGRPC.setConveyorIP(conveyorIP)

    unittest.main()

    print("LazySusanTester: stopping the server")
    server.server.stop(None) # grace period = None
    logging.info('Finished')