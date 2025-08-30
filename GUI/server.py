# This module implements the backend server for the LEGO Sorting Machine GUI.
# It provides REST API endpoints for managing inventory and logs, as well as
# handling system configurations and interactions with other components.
# The server uses Flask for API handling, SQLAlchemy for database management,
# and Twilio for sending SMS notifications.
# It also uses gRPC for communication with other components of the system.

from __future__ import print_function
import logging
import sys
import os
from datetime import datetime
import pytz

# Add the Firebase directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../Firebase")))
from Firebase.FirebaseAPI import updateConfigs, grabIP, getSystemStatus

import grpc
from grpcComms import server
from grpcComms import messages_pb2
from grpcComms import messages_pb2_grpc
from google.protobuf import empty_pb2

from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy

from flask_cors import CORS

from twilio.rest import Client

TWILIO_ACCOUNT_SID = "ACbbe867664983433b64dedc875670e11d"  # Replace with your Twilio Account SID
TWILIO_AUTH_TOKEN = "6e4cb12c52e1b629fec82cc9f08965b0"  # Replace with your Twilio Auth Token
TWILIO_PHONE_NUMBER = "+14846964332"  # Replace with your Twilio phone number

# Sends an SMS notification using Twilio API
# Parameters:
#     message (str): Message to be send_sms_notification
#     recipient_phone (str): Recipient's phone number in form +1xxxxxxxxxx
def send_sms_notification(message, recipient_phone):
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    try:
        message = client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=recipient_phone
        )
        print(f"SMS sent to {recipient_phone}. SID: {message.sid}")
    except Exception as e:
        print(f"Error sending SMS: {e}")

# Convert the current time to EST 
# Returns:
#     datetime object representing the current time in EST timezone
def estnow():
    est = pytz.timezone('US/Eastern')
    return datetime.now(est)

conveyorIP = grabIP("conveyorBeltRPi")
susanIP = grabIP("lazySusanRPi")
cameraIP = grabIP("cameraRPi")
port = "50051"

app = Flask(__name__)
CORS(app)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///localdb.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# Configure Flask-Mail
# TODO 

# Define Inventory Model
class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    count = db.Column(db.Integer, nullable=False)
    max_count = db.Column(db.Integer, nullable=False)
    content = db.Column(db.String(80), unique=True, nullable=False)

# Define Logs Model
class Logs(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    time = db.Column(db.DateTime, default=estnow, nullable=False)
    log = db.Column(db.Text, nullable=False)

# Create database tables
with app.app_context():
    db.create_all()


# GET method - Retrieve all inventory items
@app.route("/inventory", methods=["GET"])
def get_inventory():
    items = Inventory.query.all()
    return jsonify([
        {"id": item.id, "count": item.count, "max_count": item.max_count, "content": item.content}
        for item in items
    ])

# POST method - Add a new inventory item
@app.route("/inventory", methods=["POST"])
def add_inventory():
    data = request.get_json()
    if not all(key in data for key in ["count", "max_count", "content"]):
        return jsonify({"error": "Missing fields"}), 400

    # ensure content is kept lowercase
    data["content"] = data["content"].lower()

    # ensure content is unique
    if Inventory.query.filter_by(content=data["content"]).first():
        return jsonify({"error": "Item already exists"}), 400
    
    new_item = Inventory(count=data["count"], max_count=data["max_count"], content=data["content"])
    db.session.add(new_item)

    new_log = Logs(log=f"{data['content']} bin added with Count: {data['count']} and Max Count: {data['max_count']}")
    db.session.add(new_log)
    
    db.session.commit()

    return jsonify({"message": "Item added", "id": new_item.id}), 201

# LOCAL POST method - Add a new inventory item
# Parameters: 
#     content (str): The content of the inventory item
#     max_count (int): The maximum count of the inventory item  
#     count (int): The current count of the inventory item (default is 0)
# Returns:
#     dict: A dictionary containing the message and the ID of the new item and successful status code
def add_inventory_item(content, max_count, count=0):
    # ensure content is kept lowercase
    content = content.lower()

    # ensure content is unique
    if Inventory.query.filter_by(content=content).first():
        return {"error": "Item already exists"}, 400

    new_item = Inventory(count=count, max_count=max_count, content=content)
    db.session.add(new_item)

    new_log = Logs(log=f"{content} bin added with Count: {count} and Max Count: {max_count}")
    db.session.add(new_log)
    
    db.session.commit()

    return {"message": "Item added", "id": new_item.id}, 201

# PUT method - Update inventory count by 1
@app.route("/inventory/<string:content>", methods=["PUT"])
def increment_inventory(content):
    item = Inventory.query.filter_by(content=content).first()
    
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    # Verify if max count is reached and handle the case
    if item.count >= item.max_count:
        # Add a log entry
        new_log = Logs(log=f"{item.content} bin reached max count of {item.max_count}")
        db.session.add(new_log)
        db.session.commit()

        # Send an SMS notification
        send_sms_notification(
            message=f"Hi, This is your LEGO Sorting Machine. The bin for the {item.content} pieces has reached its maximum capacity of {item.max_count}.",
            recipient_phone="+16132525784"  # Replace with the recipient's phone number
        )
        print("SMS sent to recipient.")

        return jsonify({"error": "Item reached max count"}), 400
    # Increment the count by 1
    item.count += 1

    # Add a log entry
    new_log = Logs(log=f"{item.content} bin had 1 piece added")
    db.session.add(new_log)

    db.session.commit()
    
    return jsonify({"message": "Item count updated", "id": item.id, "new_count": item.count})

# LOCAL PUT method - Set all counts of inventory to 0
# Returns:
#     dict: A dictionary containing the message
def set_all_inventory_count_zero():
    items = Inventory.query.all()
    for item in items:
        item.count = 0
        new_log = Logs(log=f"{item.content} bin set to 0")
        db.session.add(new_log)

        db.session.commit()
    
    return jsonify({"message": "All counts successfully set to 0"})

# DELETE method - Clean (delete) all entries from the inventory
@app.route("/inventory/clean", methods=["DELETE"])
def delete_all_inventory():
    try:
        num_rows_deleted = db.session.query(Inventory).delete()
        db.session.commit()
        return jsonify({"message": f"Successfully deleted {num_rows_deleted} entries from the inventory."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# POST method - Add a new log entry
@app.route('/logs', methods=['POST'])
def add_log():
    data = request.get_json()
    if "log" not in data:
        return jsonify({"error": "Missing fields"}), 400

    new_log = Logs(log=data["log"])
    db.session.add(new_log)
    db.session.commit()

    return jsonify({"message": "Log added", "id": new_log.id}), 201

# GET method - Retrive all log entries
@app.route('/logs', methods=['GET'])
def get_logs():
    logs = Logs.query.order_by(Logs.time.desc()).all()
    return jsonify([
        {"id": log.id, "time": log.time.isoformat(), "log": log.log}
        for log in logs
    ])
    

# DELETE method - Clean (delete) all log entries
@app.route("/logs/clean", methods=["DELETE"])
def delete_all_logs():
    try:
        num_rows_deleted = db.session.query(Logs).delete()
        db.session.commit()
        return jsonify({"message": f"Successfully deleted {num_rows_deleted} entries from the logs."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# POST method - Action after start pressed on GUI
# This method takes the user selected options and
# updates the configs in the Firebase database.
# Then, previous logs are deleted and inventory is 
# updated with the new configs.
# It then broadcasts a message for the other components
# to update their configs.
@app.route('/start-pressed', methods=['POST'])
def start_pressed():
    data = request.get_json()

    print(f"Configs Received: {data}")
    configs = {
        "configs": {
            "binConfigs": {
                "bin0": data['selectedOptions'][0],
                "bin1": data['selectedOptions'][1],
                "bin2": data['selectedOptions'][2],
                "bin3": data['selectedOptions'][3]
            },
            "sortingStyle": data['sortingStyle'],
            "systemRunning": data['systemStatus']
        }
    }

    updateConfigs(configs)      # push configs to the Firebase

    delete_all_inventory()
    delete_all_logs()
    for content in data['selectedOptions']:
        add_inventory_item(content, data['limitPerBin'], 0)
    
    # NOTE Might be commented out for Unit Test
    if (data['systemStatus'] == 1):
        with grpc.insecure_channel(f"{conveyorIP}:{port}") as channel:
            stub = messages_pb2_grpc.grpcCommsStub(channel)
            response = stub.StartMovingBelt(empty_pb2.Empty())
    
    # update config to camera, susan, and conveyor
    with grpc.insecure_channel(f"{susanIP}:{port}") as channel:
        stub = messages_pb2_grpc.grpcCommsStub(channel)
        response = stub.UpdateConfig(empty_pb2.Empty())

    with grpc.insecure_channel(f"{cameraIP}:{port}") as channel:
        stub = messages_pb2_grpc.grpcCommsStub(channel)
        response = stub.UpdateConfig(empty_pb2.Empty())

    with grpc.insecure_channel(f"{conveyorIP}:{port}") as channel:
        stub = messages_pb2_grpc.grpcCommsStub(channel)
        response = stub.UpdateConfig(empty_pb2.Empty())

    print("Process Started!")
    return jsonify({"message": "Start button pressed"}), 200

# POST method - Action after restart pressed on GUI
# All logs are deleted and inventory items hav their
# count set to 0.
@app.route('/reset-pressed', methods=['POST'])
def reset_button():
    delete_all_logs()
    set_all_inventory_count_zero()

    return jsonify({"message": "Logs and Inventory reset"}), 200

# POST method - Action after stop pressed on GUI
# When stop is pressed, configs are updated with systemStatus = 0
# and a log is added to the database.
# Conveyor, camera, and lazy susan are notified to update configs.
@app.route('/stop-pressed', methods=['POST'])
def stop_button():
    data = request.get_json()
    print(data)
    configs = {
        "configs": {
            "binConfigs": {
                "bin0": data['selectedOptions'][0],
                "bin1": data['selectedOptions'][1],
                "bin2": data['selectedOptions'][2],
                "bin3": data['selectedOptions'][3]
            },
            "sortingStyle": data['sortingStyle'],
            "systemRunning": data['systemStatus']
        }
    }
    updateConfigs(configs)

    new_log = Logs(log=f"Stop button pressed. System stopping.")
    db.session.add(new_log)
    db.session.commit()

    # NOTE Might be commented out for Unit Test
    # update config to camera, susan, and conveyor
    with grpc.insecure_channel(f"{susanIP}:{port}") as channel:
        stub = messages_pb2_grpc.grpcCommsStub(channel)
        response = stub.UpdateConfig(empty_pb2.Empty())

    with grpc.insecure_channel(f"{cameraIP}:{port}") as channel:
        stub = messages_pb2_grpc.grpcCommsStub(channel)
        response = stub.UpdateConfig(empty_pb2.Empty())

    with grpc.insecure_channel(f"{conveyorIP}:{port}") as channel:
        stub = messages_pb2_grpc.grpcCommsStub(channel)
        response = stub.UpdateConfig(empty_pb2.Empty())
        
    return jsonify({"message": "Stop button pressed"})

# GET method - Retrieve system status
@app.route('/system-status', methods=['GET'])
def get_system_status():
    return {"status": getSystemStatus()}

# GRPC Receiver class for handling messages from other components
# This class is used to receive messages from the conveyor, camera, and lazy Susan
# and log them in the database.
class GUIReceiver(messages_pb2_grpc.grpcCommsServicer):
    def ErrorOccured(self, request, context):
        print(f"Error message received: {request.errorMessage}")
         # Add a log entry
        new_log = Logs(log=f"Error Received: {request.errorMessage}")
        db.session.add(new_log)

        db.session.commit()
        return empty_pb2.Empty()
        


    
# Run the Flask app
if __name__ == "__main__":
    server.startReciever(GUIReceiver, 0, "GUI", "50052")
    app.run(debug=True)