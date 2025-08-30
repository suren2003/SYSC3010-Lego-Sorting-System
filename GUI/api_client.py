# This module provides functions to interact with the backend API for managing inventory and logs.
# It includes functionality to fetch, add, update, and delete inventory items and logs.
# This module's aim is to abstract away the API calls and provide simple interface for other components.

import os
import requests
import json
from GUI.helper_functions import camera

BASE_URL = "http://127.0.0.1:5000"

# Helper function used to create a JSON Response
# Parameters:
#    message: string of response message
#    status_code: integer of status code (default: 200)
# Return:
#    Tuple with a JSON and status code int
def create_json_response(message, status_code=200):
    response = {
        "message": message
    }
    # Convert the Python dictionary to a JSON string
    response_json = json.dumps(response)
    # Return the JSON string as the response
    return response_json, status_code

# Fetch the inventory data from the API
# Sends a GET request to retrieve inventory data from the backend.
# Return:
#    Response object from the GET request
def get_inventory():
    response = requests.get(f"{BASE_URL}/inventory")
    print(f"GET /inventory response: {response.json()} status code: {response.status_code}")
    response.raise_for_status()  # Raise an error if the request fails
    return response

# Add a new item to the inventory via a POST request
# Parameters:
#    content: string representing the name or description of the item
#    max_count: integer representing the maximum count of the item
#    count: integer representing the current count of the item (default: 0)
# Return:
#    Response object from the POST request
def add_inventory_item(content, max_count, count=0):
    payload = {
        "content": content,
        "count": count,
        "max_count": max_count
    }
    response = requests.post(f"{BASE_URL}/inventory", json=payload)
    print(f"POST /inventory payload: {payload} response: {response.json()}, status code: {response.status_code}")
    return response  # Return the server's response

# Update an existing inventory item by increasing its count
# Parameters:
#    content: string representing the name or identifier of the inventory item
# Return:
#    Response object from the PUT request
def update_inventory_item(content):
    url = f"{BASE_URL}/inventory/{content}"
    response = requests.put(url)
    print(f"PUT /inventory/{content} response: {response.json()}, status code: {response.status_code}")
    return response

# Delete all inventory items via a DELETE request
# Sends a DELETE request to remove all inventory items from the backend.
# Return:
#    Response object from the DELETE request
def clean_inventory():
    url = f"{BASE_URL}/inventory/clean"
    response = requests.delete(url)
    try:
        response_json = response.json()
    except requests.exceptions.JSONDecodeError:
        response_json = {"message": "No content"}
    print(f"DELETE /inventory/clean response: {response_json}, status code: {response.status_code}")
    return response

# Delete all log entries via a DELETE request
# Sends a DELETE request to remove all log entries from the backend.
# Return:
#    Response object from the DELETE request
def clean_logs():
    url = f"{BASE_URL}/logs/clean"
    response = requests.delete(url)
    try:
        response_json = response.json()
    except requests.exceptions.JSONDecodeError:
        response_json = {"message": "No content"}
    print(f"DELETE /logs/clean response: {response_json}, status code: {response.status_code}")
    return response

# Add a new log entry via a POST request
# Parameters:
#    log_message: string representing the log message to add
# Return:
#    Response object from the POST request
def add_log(log_message):
    payload = {
        "log": log_message
    }
    response = requests.post(f"{BASE_URL}/logs", json=payload)
    print(f"POST /logs payload: {payload} response: {response.json()}, status code: {response.status_code}")
    return response

# Fetch the log entries from the API
# Sends a GET request to retrieve all log entries from the backend.
# Return:
#    Response object from the GET request
def get_logs():
    response = requests.get(f"{BASE_URL}/logs")
    print(f"GET /logs response: {response.json()} status code: {response.status_code}")
    response.raise_for_status()  # Raise an error if the request fails
    return response

# Take an image via the camera endpoint
# Parameters:
#    image_location: string representing the file path where the image will be saved
# Return:
#    Tuple with a JSON response and status code
def take_image(image_location):
    # Ensure the directory exists
    directory = os.path.dirname(image_location)
    if not os.path.exists(directory):
        try:
            os.makedirs(directory)  # Create the directory if it doesn't exist
            print(f"Directory {directory} created.")
        except Exception as e:
            print(f"Error creating directory: {e}")
            return create_json_response("Failed to create directory", 500)

    # Initialize the camera
    camera_i = None
    try:
        camera_i = camera.get_camera()
        if not camera_i:
            return create_json_response("Camera initialization failed", 500)

        # Capture the image and save it to the specified location
        camera_i.capture_file(image_location)
        print(f"POST Image saved at {image_location} status code: 200")
        return create_json_response("Picture taken", 200)
    except Exception as e:
        print(f"Error capturing image: {e}")
        return create_json_response("Failed to capture image", 500)
    finally:
        # Ensure the camera is cleaned up
        if camera_i:
            try:
                camera_i.close()  # Release the camera resources
                print("Camera resources released.")
            except Exception as e:
                print(f"Error releasing camera resources: {e}")