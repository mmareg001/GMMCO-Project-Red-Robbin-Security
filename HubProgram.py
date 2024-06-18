import paho.mqtt.client as mqtt
import json
import cryptocode # library for encoding/decoding
import sqlite3
from EncryptionCode import *
import time

# code for creating database tables

#conn = sqlite3.connect("GMMCO-Project/HubDatabase")
#cursor = conn.cursor()

#sql = '''CREATE TABLE User(
#    USERNAME CHAR(30) NOT NULL,
#    PASSWORD CHAR(60) NOT NULL
#)'''
#cursor.execute(sql)

# device classes including child classes

class Devices(): # A class for all of the devices
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState): # constructor for all devices
        self.DeviceID = DeviceID # unique id for the device
        self.DeviceName = DeviceName # name of the device
        self.DeviceTopic = DeviceTopic # topic for mqtt
        self.PowerState = PowerState # is the power on y/n

class Trackers(Devices): # Child of the devices class, specialised for trackers
    def __init__(self, DeviceID, DeviceName, DeviceTopic, Muted, Distance):
        Devices.__init__(self, DeviceID, DeviceName, DeviceTopic, PowerState) # calling the constructor from the devices class
        self.Muted = Muted
        self.Distance = Distance

class Alarm(Devices):
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState, IntruderState):
        Devices.__init__(self, DeviceID, DeviceName, DeviceTopic, PowerState)
        self.IntruderState = IntruderState # has an intruder been detected y/n

class Cameras(Devices):
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState):
        Devices.__init__(self, DeviceID, DeviceName, DeviceTopic, PowerState)

class Locks(Devices):
    def __init__(self, DeviceID, DeviceName, DeviceTopic, PowerState):
        Devices.__init__(self, DeviceID, DeviceName, DeviceTopic, PowerState)

# program classes
class UserProgram():
    def __init__(self):
        #self.Username = get username from database
        #self.Password = get Password from database (decode it)
        self.Password = "Hello"
        self.isAuthed = False
    
    def verifyLogin(self, client, userdata, msg):
        data = msg.payload.decode() # decodes the msg
        print(data) # decrypts the msg from its encoded state (seperate to the payload decode)
        data = decryptVar(data)
        print(data)
        if self.Password == data: # compares the msg to the password
            client.publish("GMMCO/Hub/Verification", True) # sends true if the same
            self.isAuthed = True
        else:
            client.publish("GMMCO/Hub/Verification", False) # sends false if not the same
    



# mqtt methods

def on_connect(client, userdata, flags, rc): #function used when the client establishes a connection
    if rc == 0:
        client.connect_flag = True #shows state of connection
        print("connected") # visual output to test connection
        client.subscribe("GMMCO/#") # subscribes to all GMMCO topics, due to it being the hub and most likely to interact on each topic
    else:
        print("Bad connection, returned code =", rc) #if failed connection gives value description

def on_message(client, userdata, msg): # on message method, runs function depending on topic
    topic = msg.topic #find topic for debugging
    if topic == "GMMCO/User/Verification": # checks the topic and follows depending on what it is 
        print("Message received")
        User.verifyLogin(client,userdata,msg) # runs the verify password function
    else:
        print(topic) # prints the topic, this is for debugging

def on_publish(client,userdata,rc): # on publish method, for checking
    print("Message sent")





# program functions

    







#main
client = mqtt.Client() # creates instance client
client.on_connect = on_connect # assigns on_connect
client.on_publish = on_publish # assings on_publish
client.on_message = on_message # assigns on_message
User = UserProgram()

try:
    client.connect("broker.hivemq.com", 1883) #connects to the hivemq broker
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1) #exits the program
   
client.loop_start()
while True:
    time.sleep(2)
    if User.isAuthed == True:
        print("Yes")
    else:
        print("No")
    