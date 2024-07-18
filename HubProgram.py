import paho.mqtt.client as mqtt
import json
import sqlite3
from EncryptionCode import *
import time

# code for creating database tables


#conn = sqlite3.connect("GMMCO-Project/hubDatabase")
#cursor = conn.cursor()

#sql = '''CREATE TABLE UserTable(
#    USERNAME CHAR(30) NOT NULL,
#    PASSWORD CHAR(60) NOT NULL
#)'''
#cursor.execute(sql)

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
    print("Message received")
    topicFiltering(client, userdata, msg)
    
def on_publish(client,userdata,rc): # on publish method, for checking
    print("Message sent")


# program classes######

class Program():
    def __init__(self):
        self.isConnected = False

class UserProgram(Program):
    def __init__(self):
        super().__init__()
        # Assuming fetching from the database
        self.Username, self.Password = self.fetchCredentials()
        self.isAuthed = False
    
    def verifyLogin(self, client, userdata, data):
        NameData, PassData = UsernamePasswordSplit(data)
        print(NameData, PassData)
        print(self.Username,decryptVar(self.Password))
        if decryptVar(self.Password) == decryptVar(PassData) and self.Username == NameData: # compares the msg to the password
            client.publish("GMMCO/Hub/Verification", True) # sends true if the same
            self.isAuthed = True
        else:
            client.publish("GMMCO/Hub/Verification", False) # sends false if not the same
        print(self.isAuthed)

    def fetchCredentials(self):
        conn = sqlite3.connect("GMMCO-Project/hubDatabase")
        cursor = conn.cursor()
        cursor.execute("SELECT USERNAME, PASSWORD FROM UserTable LIMIT 1")
        result = cursor.fetchone()
        conn.close()
        if result:
            return result[0], result[1]  # Using decryptVar instead of cryptocode
        else:
            return None, None

    def changePassword(self, data):
        if decryptVar(self.Password) != decryptVar(data):
            conn = sqlite3.connect("GMMCO-Project/hubDatabase")
            cursor = conn.cursor()
            cursor.execute("UPDATE UserTable SET PASSWORD = ? WHERE PASSWORD = ?", (data,self.Password))
            conn.commit()
            conn.close()
            self.Password = data
            print("Changed Password")
        else:
            return 0 
    
    def changeUsername(self, data):
        if self.Username != data:
            conn = sqlite3.connect("GMMCO-Project/hubDatabase")
            cursor = conn.cursor()
            cursor.execute("UPDATE UserTable SET USERNAME = ? WHERE USERNAME = ?", (data,self.Username))
            conn.commit()
            conn.close()
            self.Username = data
            print("Changed Username")
        else:
            return 0 

# program functions######

def UsernamePasswordSplit(msg):
    i = 0
    NameData = ''
    PassData = ''
    for letters in msg:
        if letters.isdigit() != True:
            NameData += letters
            i += 1
        else:
            break
    for x in range(i,len(msg)):
        PassData += msg[x]
    return NameData,PassData


def topicFiltering(client, userdata, msg):
    global tempTimer
    topic = msg.topic # find topic for debugging
    topicSplit = topic.split("/") #splits the topic into a list seperated by /
    data = msg.payload.decode() # decodes the msg
    print(data)

    if topic == "GMMCO/User/Verification": # checks the topic and follows depending on what it is 
        UserProgramInstance.verifyLogin(client, userdata, data) # runs the verify password function

    elif topicSplit[-1] == "PingResponse":
        pingResponse(topicSplit[1])

    elif topic == "GMMCO/Alarm/IntruderDetected":
        if tempTimer == 5: 
            client.publish("GMMCO/Hub/User/IntruderDetected", "True")
            tempTimer = 0
        else:
            tempTimer += 1

    elif topicSplit[1] == "Tracker" and topicSplit[-1] == "Warning":
        data = json.loads(msg.payload.decode())
        trackerWarning(data)

    elif topic == "GMMCO/Lock/State": ###
        lockState(data)

    elif topic == "GMMCO/User/ChangePassword": ###
        UserProgramInstance.changePassword(data)
    
    elif topic == "GMMCO/User/ChangeUsername": ###
        UserProgramInstance.changeUsername(data)

    elif topic == "GMMCO/User/AlarmResponse": ###
        userAlarmResponse()

    elif topic == "GMMCO/User/Lock":
        userLock(data)

    elif topic == "GMMCO/User/TrackerMute":
        userTrackerMute()

    else:
        print("Unhandled topic:", topic) # prints the topic, this is for debugging

def trackerWarning(data):
    longitude = data.get('longitude')
    latitude = data.get('latitude')
    tracker_name = data.get('tracker_name')
    print(longitude, latitude, tracker_name)
    locationMessage = {
        'tracker_name': tracker_name,
        'longitude':longitude,
        'latitude':latitude
    }
    client.publish("GMMCO/Hub/User/TrackerWarning", json.dumps(locationMessage))

def userLock(data):
    if eval(data) == True:
        client.publish("GMMCO/Hub/Lock", "True")
    else:
        client.publish("GMMCO/Hub/Lock", "False")

def lockState(data):
    client.publish("GMMCO/Hub/User/LockState", data)    
    
def pingResponse(topic):
    if topic == "User":
        UserProgramInstance.isConnected = "True"
    if topic == "Camera":
        CameraProgram.isConnected = "True"
    if topic == "Tracker":
        TrackerProgram.isConnected = "True"
    if topic == "Lock":
        LockProgram.isConnected = "True"
    if topic == "Alarm":
        AlarmProgram.isConnected = "True"

def pingRequest(startTime, Programs):
    if int((time.time() - startTime)%45) == 0:
        for theProgram in Programs:
            theProgram.isConnected = "False"
        client.publish("GMMCO/Hub/PingRequest", "1")
        time.sleep(1)
        msg = ("Hub:"+UserProgramInstance.isConnected+":Camera:"+CameraProgram.isConnected+":Tracker:"+TrackerProgram.isConnected+":Lock:"+LockProgram.isConnected+":Alarm:"+AlarmProgram.isConnected)
        print(msg)
        client.publish("GMMCO/Hub/User/Connections",msg)




#main######

client = mqtt.Client() # creates instance client
client.on_connect = on_connect # assigns on_connect
client.on_publish = on_publish # assings on_publish
client.on_message = on_message # assigns on_message
global tempTimer
tempTimer = 0 # temp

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
    pingRequest(startTime, Programs)
    #if UserProgramInstance.isAuthed == True:


    