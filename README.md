# Computer-Vision LEGO Sorting Machine

## SYSC 3010A L1-G5

<img src="Common/project_image.png">

### Members

- Karran Dhillon
- Elizabeth Lorange
- John Danen
- Suren Kulasegaram
- Abdullah Baseem

### TA

- Albert Lin

## Project Description

Many Lego builders like to keep their Lego pieces sorted to make building more efficient. Sorting pieces manually is a slow and tedious task that can take the fun out of building. This is why our team has created a system for automatically sorting Lego pieces based on colour. Our project consists of four major components. A camera for detecting the colour of each piece, a lazy Susan table with bins mounted on top for collecting each piece, a conveyor for moving each piece into the view of the camera and into the bins, and a GUI to make it easy for users to configure the system and provide live inventory tracking of sorted pieces. With the help of our system, users can better plan their builds and have an overall better building experience.

## Project Repository

The repository consists of multiple sub directories. Each directory holds the code for a component or a demo.

- **Camera**: Code for the object detection, and it is housed on the CameraRPi.
- **Common**: General variable/data shared throughout the components.
- **conveyorBelt**: Code for the conveyor belt and ultra sonic sensor functionality. It is housed on ConveyorMotorRPi.
- **End2EndDemo**: Code used in End to End Demonstration. The code is in a unit test format and each file is named with the component it covers.
- **Firebase**: Code for the Firebase API used by the other components and configurations file to connect to the database.
- **grpcComms**: This is the code that enables all the inter RPi/component communications
- **GUI**: This is the code for the Frontend of the GUI and Backend including the local database and an API to interface the datbase.
- **LazySusan**: Code for the fuctionality of the LazySusan. This code will be run on the LazySusanRPi.
- **UnitTest**: These are the Unit Tests for each component and these were used in the Unit Test Demo.
- **WeeklyUpdates**: Weekly updates from each group member on their own and the group's progress.

## Setup Instructions

1. Create a python virtual environment
   > `python -m venv venv --system-site-packages` or `python3 -m venv venv --system-site-packages`
2. Enter the virtual environment
   > `source venv/bin/activate`
3. Install the following additional python packages:

   > `pip install grpcio`

   > `pip install grpcio-tools`

   > `pip install protobuf` (should already be installed if the above grpcio-tools is run)

   > `pip install pyrebase4`

4. Install the following packages for the ConveyorMotorRPi:

   > `pip install gpiozero`

   > `sudo apt install python3-rpi.gpio`

5. Install the following packages for the CameraRPi:

   > `pip install opencv-python`

   > `pip install numpy`

6. Navigate into the GUI directory and install the following packages for the Backend:

   > `cd GUI`

   > `sudo apt install sqlite3`

   > `pip install flask`

   > `pip install flask-sqlalchemy`

   > `pip install flask-cors`

   > `pip install pytz`

   > `pip install twilio`

7. Navigate into the Frontend sub directory and install the following packages for the Frontend:

   > `cd Frontend`

   > `sudo apt install -y nodejs npm`

   > `npm install`

8. Ready to go!
9. To exit the virtual environment:
   > `deactivate`

## Developer Setup Instructions

1. Follow Setup Instructions above
2. Create a mydbconfig.py for interfacing to the firebase

   2.1) navigate to sysc3010-project-l1-g5/Firebase

   2.2) run the following

   > `cp dbconfig.py mydbconfig.py`

   2.3) in mydbconfig.py change the necessary variables.

3. Adding automatic IP push to DB at startup (on RPi)

   3.1) On terminal type

   > `crontab -e`

   3.2) Add the following to the end of the file

   > `@reboot sleep 30 && <path_to_venv_folder>/bin/python <path_to_project_directory>/Firebase/FirebaseAPI.py &`

   For example: `@reboot sleep 30 && /home/karrandhillonpi/ws/sysc3010-project-l1-g5/venv/bin/python /home/karrandhillonpi/ws/sysc3010-project-l1-g5/Firebase/FirebaseAPI.py &`

   3.3) Save the crontab file (cntrl-s, cntrl-x in nano editor)

   3.4) Make sure `pyrebase4` is installed not pyrebase. You may need to reinstall your virtual env

## Verify Installations

Unit Test can be run in order to verify that all installations have been installed correctly and the software is functioning as expected. Before beginning the following steps ensure all the hardware is set up.

### GUI

1. Open 2 terminal windows on the CameraRPi and navigate to the 'GUI' directory:
   > `cd GUI`
2. Start the Backend server in one of the terminals:
   > `python server.py`
3. In the second terminal window, navigate to the 'gui' sub directory and run this command to start the Frontend:
   > `cd Frontend` <br> `npm start`
4. On a browser navigate to this link:
   > `127.0.0.1:3000`
5. If a GUI if visible, then the GUI has been successfully installed.

### RPi Components

1. Open a terminal on the CameraRPi and navigate to the UnitTest directory:
   > `cd UnitTest`
2. Place a red LEGO piece in front of the camera and start the Unit Test:
   > `python CameraUnitTest.py`
   - This test will ensure that the Pi can update the local database and object detection can detect a red piece.
3. Repeat Step 1 but on the ConveyorMotorRPi and run its Unit Test:
   > `python conveyorBeltTest.py`
   - This will ensure the conveyor belt moves and the ultrasonic sensor can detect something in front of it.
   - If the conveyor belts is moving and no errors received from the Unit Test, then installations for this component was successful.
4. Repeat Step 1 on the LazySusanRPi and run its Unit Test:
   > `python LazySusanTest.py`
   - This will test that LazySusan will turn properly and also that the Firebase can be read and written to.
   - If the LazySusan is turning and there are no errors from the Unit Test then this Pi's installations were successful.

## Starting the System

The following steps assume that all the hardware is setup accurately and all required packages are installed.

### Lazy Susan

1. Open a terminal on the LazySusanRPi.
2. Navigate into the LazySusan directory:
   > `cd LazySusan`
3. Run the following command to start the Lazy Susan:
   > `sudo pigpiod`
   > `python ServoMotor.py`

### Conveyor Belt

1. Open a terminal on the ConveryMotorRPi.
2. Navigate into the conveyorBelt directory:
   > `cd conveyorBelt`
3. Run the following command to start the Conveyor Belt:
   > `python conveyorBelt.py`

### Camera

1. Open a terminal on the CameraRPi.
2. Navigate into the Camera directory:
   > `cd Camera`
3. Run the following command to start the Camera:
   > `python messaging.py`

### GUI

1. Open two terminal windows on the CameraRPi.
2. Navigate to the GUI directory on both terminals:
   > `cd GUI`
3. Run the following command on one terminal to start the Backend server:
   > `python server.py`
4. Navigate to the Frontend sub directory on the second terminal:
   > `cd Frontend`
5. Run the following command on the second terminal to start the Frontend:
   > `npm start`
6. On a browser navigate to `127.0.0:3000` to view and interact with the GUI.
