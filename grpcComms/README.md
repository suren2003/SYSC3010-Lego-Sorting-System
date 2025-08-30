# gRPC Communication
Our project makes use of the gRPC framework for our end-2-end communication. 
The messages.proto file defines the remote procedure calls and messages to be sent between the RPis.
The protobuf compiler then uses messages.proto to generate the following files to implement the messages:
* messages_pb2.py
* messages_pb2.pyi
* messages_pb2_grpc.py

The server.py file creates an interface to make it easier for each RPi to initialize a message reciever.S


## Editing messages.proto
When editing the message.proto file you can run the protobuf compiler the regenerate the files using the following command:
```
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. --pyi_out=. grpcComms/messages.proto
```