import paho.mqtt.client as mqtt
import json
import sqlite3
from EncryptionCode import *
import time

# code for creating database tables

conn = sqlite3.connect("GMMCO-Project/HubDatabase")
cursor = conn.cursor()

#sql = '''CREATE TABLE UserTable(
#    USERNAME CHAR(30) NOT NULL,
#    PASSWORD CHAR(60) NOT NULL
#)'''
#cursor.execute(sql)


# device classes including child classes
class Devices(): 
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState): 
        self.DeviceID = DeviceID 
        self.DeviceName = DeviceName 
        self.DeviceTopic = DeviceTopic 
        self.PowerState = PowerState 

class Trackers(Devices): 
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState, Muted, Distance):
        super().__init__(DeviceID, DeviceName, DeviceTopic, PowerState)
        self.isMuted = Muted
        self.Distance = Distance

class Alarm(Devices):
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState, IntruderState):
        super().__init__(DeviceID, DeviceName, DeviceTopic, PowerState)
        self.IntruderState = IntruderState 

class Cameras(Devices):
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState):
        super().__init__(DeviceID, DeviceName, DeviceTopic, PowerState)

class Locks(Devices):
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState):
        super().__init__(DeviceID, DeviceName, DeviceTopic, PowerState)

# program classes
class Program():
    def __init__(self):
        self.isConnected = False

class UserProgram(Program):
    def __init__(self):
        super().__init__()
        # Assuming fetching from the database
        self.Username, self.Password = self.FetchCredentials()
        self.isAuthed = False
    
    def verifyLogin(self, client, userdata, msg):
        data = msg.payload.decode() # decodes the msg
        print(data) # decrypts the msg from its encoded state (seperate to the payload decode)
        data = decryptVar(data)
        print(data)
        if self.Password == data: # compares the msg to the password
            client.publish("GMMCO/Hub/Verification", True) # sends true if the same
            self.isAuthed = True
            global timeSince
            timeSince = time.time()
        else:
            client.publish("GMMCO/Hub/Verification", False) # sends false if not the same

    def FetchCredentials(self):
        conn = sqlite3.connect("GMMCO-Project/HubDatabase")
        cursor = conn.cursor()
        cursor.execute("SELECT USERNAME, PASSWORD FROM UserTable LIMIT 1")
        result = cursor.fetchone()
        conn.close()
        if result:
            return result[0], decryptVar(result[1])  # Using decryptVar instead of cryptocode
        else:
            return None, None

# mqtt methods

def on_connect(client, userdata, flags, rc): #function used when the client establishes a connection
    if rc == 0:
        client.connect_flag = True #shows state of connection
        print("connected") # visual output to test connection
        client.subscribe("GMMCO/User/#") # subscribes to all GMMCO topics, due to it being the hub and most likely to interact on each topic
        client.subscribe("GMMCO/Alarm/#")
        client.subscribe("GMMCO/Tracker/#")
        client.subscribe("GMMCO/Lock/#")
        client.subscribe("GMMCO/Camera/#")
    else:
        print("Bad connection, returned code =", rc) #if failed connection gives value description

def on_message(client, userdata, msg):
    topic = msg.topic # find topic for debugging
    topicSplit = topic.split("/")
    if topic == "GMMCO/User/Verification": # checks the topic and follows depending on what it is 
        print("Message received")
        UserProgramInstance.verifyLogin(client, userdata, msg) # runs the verify password function
    elif topicSplit[-1] == "PingResponse":
        PingResponse(topicSplit[1])
    else:
        print("Unhandled topic:", topic) # prints the topic, this is for debugging

def on_publish(client,userdata,rc): # on publish method, for checking
    print("Message sent")





# program functions

def PingResponse(topic):
    if topic == "User":
        UserProgramInstance.isConnected == True
    if topic == "Camera":
        CameraProgram.isConnected == True
    if topic == "Tracker":
        TrackerProgram.isConnected == True
    if topic == "Lock":
        LockProgram.isConnected == True
    if topic == "Alarm":
        AlarmProgram.isConnected == True

#main
client = mqtt.Client() # creates instance client
client.on_connect = on_connect # assigns on_connect
client.on_publish = on_publish # assings on_publish
client.on_message = on_message # assigns on_message

UserProgramInstance = UserProgram()
CameraProgram = Program()
TrackerProgram = Program()
LockProgram = Program()
AlarmProgram = Program()
Programs = [UserProgramInstance,CameraProgram,TrackerProgram,LockProgram,AlarmProgram]

try:
    client.connect("broker.hivemq.com", 1883) #connects to the hivemq broker
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1) #exits the program

startTime = time.time()
client.loop_start()
time.sleep(1)
while True:
    #if int((time.time() - startTime)%5) == 0:
    #    for theProgram in Programs:
    #        theProgram.isConnected = False
    #    print(UserProgramInstance.isConnected)
    #    client.publish("GMMCO/Hub/PingRequest", "1")
    #    UserProgramInstance.isConnected = True
    #    print(UserProgramInstance.isConnected)
    #    time.sleep(1)
    if UserProgramInstance.isAuthed == True:
        print(timeSince-time.time())

    