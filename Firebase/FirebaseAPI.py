'''
Interface to the firebase DB using this API

Lets you:
1) Read/Write the configs
2) Upload/Read the IPs of the belts
'''

import pyrebase
import socket
import asyncio
import sys

import coloredlogs
import logging

# Logging
_log = logging.getLogger("FirebaseAPI")
_log.propagate = False
coloredlogs.install(level='DEBUG',logger=_log)

sys.path.append('../')
from Firebase import mydbconfig

# Global declerations
# Cannot do otherwise as these are all static methods, that run
# independant of any callers (i.e. not an object)
config = mydbconfig.config
ipDataset = 'rpiIP'

interval_checkinterface = 10

firebase = pyrebase.initialize_app(config)
db = firebase.database()

def getLocalIP():
    '''
    returns your local IP address (before the NAT)
    '''
    hostname = socket.gethostname()
    return socket.gethostbyname(hostname + '.local')

def writeIP(rpiName):
    '''
    Writes the IP of your RPi to the firebase database

    params:
        rpiName: name of the RPI {'cameraRPi', 'lazySusanRPi', 'conveyorBeltRPi'}
    '''
    IPAddr = getLocalIP()

    db.child(ipDataset).child(rpiName).set(IPAddr)

def grabIP(rpiName):
    '''
    Grabs the IP of the given rpi

    params:
        rpiName: name of the RPI to pull the IP for {'cameraRPi', 'lazySusanRPi', 'conveyorBeltRPi'}
    '''
    # Returns the entry as an ordered dictionary (parsed from json)
    myIPs = db.child(ipDataset).get()

    myIPsList = myIPs.each()
    
    if not myIPsList:
        print("cannot find the IP for " + rpiName)
        raise RuntimeError("cannot find the IP for " + rpiName)

    for ip in myIPsList:
        if (rpiName == ip.key()):
            return ip.val()

    raise RuntimeError("cannot find the IP for " + rpiName)

def removeIP(rpiName):
    '''
    Removed the IP for the given rpi from the DB

    params:
        rpiName: name of the RPI to remove entry from Firebase
    '''
    db.child(ipDataset).child(rpiName).remove()


def run():
    loop = asyncio.get_event_loop()
    loop.run_until_complete(loop.create_task(pollIP()))

async def pollIP():
    '''
    Python's async library lets a task run in the background.
    i.e. the script wont eat CPU resources.
    '''
    while True:
        IPAddr = getLocalIP()
        _log.debug("Local IP Address: " + str(IPAddr))
        ipInDB = grabIP(mydbconfig.rpiname)
        _log.debug("Firebase IP Address: " + str(ipInDB))

        if IPAddr != ipInDB:
            writeIP(mydbconfig.rpiname)
            _log.warning(mydbconfig.rpiname + " updated to IP: " + str(IPAddr))

        await asyncio.sleep(interval_checkinterface) # periodically poll the ip (async does not eat up CPU time while sleeping)

# Update the configurations on the Firebase database
# Parameters:
#   configs: dictionary containing the configurations to be updated
def updateConfigs(configs):
    try:
        configRef = db.child("configs")

        # Fetch existing data
        existing_data = configRef.get()

        if existing_data.val() is None:
            # If no config exists, create it using set()
            configRef.set(configs)
            _log.info("Config did not exist, created new config: " + str(configs))
        else:
            # Otherwise, update existing config
            configRef.update(configs)
            _log.info("Configuration updated successfully: " + str(configs))

    except Exception as e:
        _log.error("Error updating configuration: " + str(e))

# Get the current configuration from the Firebase database
# Returns:
#    Dictionary containing the current configuration data
def getConfigs():
    configData = db.child("configs").get()

    if configData.val() is None:
        _log.error("No configuration data found.")
        return None
    return configData.val()

# Get only the bin configurations from the Firebase database
# Returns: 
#   Dictionary containing the bin configurations
def getBinConfigs():
    '''
    data will look like {0: 'red', 1: 'blue', 2: 'green', 3: 'misc'}
    data = getBinConfigs()
    print(data[0])
        red
    print(data[1])
        blue
    '''
    binConfig = db.child("configs").child("binConfigs").get()


    if binConfig.val() is None:
        _log.error("No bin configuration found.")
        return None
    
    ret = {}
    for i, bin in enumerate(binConfig.val().values()):
        ret[i] = bin
    return ret

# Update only the bin configurations in the Firebase database
# Parameters:
#   configs: dictionary containing the bin configurations to be updated
def updateBinConfigs(configs):
    '''
    configs must be in the form: {0: 'red', 1: 'blue', 2: 'green', 3: 'misc'}.
    i.e keys are integer index to the bin number, values are the bin colour
    as a string
    '''
    binConfigRef = db.child("configs").child("binConfigs")

    # Convert index keys to strings
    newConfig = {}
    for bin_num, colour in configs.items():
        newConfig['bin' + str(bin_num)] = colour
    
    # Store the configs
    binConfigRef.set(newConfig)

# Get the current system status from the Firebase database
# Returns:
#    Integer representing the system status (0: stopped, 1: running)
def getSystemStatus():
    systemStatus = db.child("configs").child("systemRunning").get()
    return systemStatus.val()

# Get the current sorting method from the Firebase database
# Returns:
#    String representing the sorting method ('colour')
def getSortingMethod():
    sortingMethod = db.child("configs").child("sortingMethod").get()
    return sortingMethod.val()

if __name__ == '__main__':
    _log.debug("Initializing ShowIP class.")
    run()


