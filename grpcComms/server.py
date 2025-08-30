# Copyright 2015 gRPC authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""This code is based on the HelloWorld.Greeter example from the gRPC GitHub."""

"""
server.py

This file implements the boilerpate function for initializing
the gRPC server and starting it.

Implemented by John Danen
"""

from concurrent import futures
import logging

import grpc
from . import messages_pb2
from . import messages_pb2_grpc

def startReciever(Reciever, timeout=None, name='Server', port="50051"):
    '''
    Start the Server (i.e. receiver) on the current device
    params:
        timeout: server can automatically block and quit after the specified timeout
        name: name of the server for print messages
        port: port to run the server on. default is 50051
    '''
    global server

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    messages_pb2_grpc.add_grpcCommsServicer_to_server(Reciever(), server)
    server.add_insecure_port("[::]:" + port)
    server.start()
    print(name + " started, listening on " + port)

    # if timeout is specified, thread will block until
    # time specified.
    server.wait_for_termination(timeout)


