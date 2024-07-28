import paho.mqtt.client as mqtt
import json
import sqlite3
from EncryptionCode import *
import time
import logging

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

conn = sqlite3.connect("hubDatabase")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='UserTable';")
table_exists = cursor.fetchone()

# If the table does not exist, create it and insert the admin user
if not table_exists:
    create_table_sql = '''
    CREATE TABLE IF NOT EXISTS UserTable (
        USERNAME CHAR(30) NOT NULL,
        PASSWORD CHAR(60) NOT NULL
    )
    '''
    cursor.execute(create_table_sql)

    insert_user_sql = '''
    INSERT INTO UserTable (USERNAME, PASSWORD) VALUES ("admin", "44)G$3G94")
    '''
    cursor.execute(insert_user_sql)

    # Commit the changes
    conn.commit()

# Close the connection
conn.close()


# MQTT Methods

def on_connect(client, userdata, flags, rc):  # Callback function for Client connection
    if rc == 0:
        client.connect_flag = True  # Flag to show state of connection
        logging.info("Connected to Broker")  # Logs connection status

        # MQTT Subscription to all non Hub, GMMCO program topics
        client.subscribe("GMMCO/User/#")
        client.subscribe("GMMCO/Alarm/#")
        client.subscribe("GMMCO/Tracker/#")
        client.subscribe("GMMCO/Lock/#")
        client.subscribe("GMMCO/Camera/#")
    else:
        logging.info("Bad connection, returned code =", rc)  # Logs connection status


def on_message(client, userdata, msg):  # Callback function for Client receiving messages
    logging.info(f"Message received TOPIC: {msg.topic}")
    topicFiltering(client, userdata, msg)  # Function to filter received msgs/topics


def on_publish(client, userdata, rc):  # Callback function for Client publishing messages
    logging.info("Message sent")


# Program Classes/Methods
class Program():  # Creating program class
    def __init__(self):
        self.isConnected = False  # Program connected status attribute


class UserProgram(Program):  # Seperate child class for UserProgram due to additional attributes
    def __init__(self):
        super().__init__()  # Inheriting Program class
        self.Username, self.Password = self.fetchCredentials()  # Fetching credentials from Database
        self.isAuthed = False

    def verifyLogin(self, client, userdata,
                    data):  # Method for comparing submitted Username/Password, allows user access
        NameData, PassData = UsernamePasswordSplit(
            data)  # Uses function to split submitted User/Pass and setting it to variables
        logging.info(f"GivenUser: {NameData}, Decrypted GivenPass: {decryptVar(PassData)}")
        logging.info(f"Username: {self.Username}, Decrypted Password: {decryptVar(self.Password)}")
        if decryptVar(self.Password) == decryptVar(PassData) and self.Username == NameData:  # Compares the User/Pass
            client.publish("GMMCO/Hub/Verification", True)  # Publishes verification response to user
            self.isAuthed = True  # Changes attribute state
        else:
            client.publish("GMMCO/Hub/Verification", False)  # Publishes verification response to user
        logging.info(f"Authentication Status: {self.isAuthed}")

    def fetchCredentials(self):  # Method for pulling data from database
        conn = sqlite3.connect("hubDatabase")
        cursor = conn.cursor()
        cursor.execute("SELECT USERNAME, PASSWORD FROM UserTable LIMIT 1")
        result = cursor.fetchone()
        conn.close()
        if result:
            return result[0], result[1]  # Returns two pieces of speerate data
        else:
            return None, None

    def changePassword(self, data):  # Method for changing password
        if decryptVar(self.Password) != decryptVar(data):  # Checks that the password is not the same
            conn = sqlite3.connect("hubDatabase")
            cursor = conn.cursor()
            cursor.execute("UPDATE UserTable SET PASSWORD = ? WHERE PASSWORD = ?",
                           (data, self.Password))  # Replaces password in database
            conn.commit()
            conn.close()
            self.Password = data
            logging.info("Changed Password")
        else:
            return 0

    def changeUsername(self, data):  # Method for changing username
        if self.Username != data:  # Checks that the username is not the same
            conn = sqlite3.connect("hubDatabase")
            cursor = conn.cursor()
            cursor.execute("UPDATE UserTable SET USERNAME = ? WHERE USERNAME = ?",
                           (data, self.Username))  # Replaces username in database
            conn.commit()
            conn.close()
            self.Username = data
            logging.info("Changed Username")
        else:
            return 0

        # Program Functions


def UsernamePasswordSplit(msg):  # Function to split recieved User/Pass
    i = 0
    NameData = ''
    PassData = ''
    for char in msg:  # Checks through every character in msg
        if char.isdigit() != True:  # Breaks when first digit found
            NameData += char
            i += 1
        else:
            break
    for x in range(i, len(msg)):
        PassData += msg[x]
    return NameData, PassData  #


def topicFiltering(client, userdata, msg):  # Function for filtering through message topics
    global tempTimer
    topic = msg.topic  # Pulls the topic of the message
    topicSplit = topic.split("/")  # Splits topic into a list
    data = msg.payload.decode()  # Decodes the msg
    logging.info(f"Data: {data}")

    # If statements for filtering topics
    if topic == "GMMCO/User/Verification":
        UserProgramInstance.verifyLogin(client, userdata, data)  # Runs the verify login method

    elif topicSplit[-1] == "PingResponse":
        pingResponse(topicSplit[1])  # Function which handles ping responses

    elif topic == "GMMCO/Alarm/IntruderDetected":
        client.publish("GMMCO/Hub/User/IntruderDetected", "True")  # Publishes alarm notification to user

    elif topicSplit[1] == "Tracker" and topicSplit[-1] == "Warning":
        data = json.loads(msg.payload.decode())  # Decodes msg and formats it in json
        trackerWarning(data)

    elif topic == "GMMCO/Lock/State":
        lockState(data)

    elif topic == "GMMCO/User/ChangePassword":
        UserProgramInstance.changePassword(data)

    elif topic == "GMMCO/User/ChangeUsername":
        UserProgramInstance.changeUsername(data)

    elif topic == "GMMCO/User/AlarmResponse":
        client.publish("GMMCO/Hub/AlarmResponse", data)

    elif topic == "GMMCO/User/Lock":
        userLock(data)

    elif topic == "GMMCO/User/TrackerMute":  # Not a feature currently added
        userTrackerMute()

    else:
        logging.info(f"Unhandled topic: {topic}")  # Logs the topic that has no filter


def trackerWarning(data):  # Function for the tracker warning

    # Gets data via json formatting
    longitude = data["longitude"]
    latitude = data["latitude"]
    tracker_name = data["tracker_name"]
    logging.info(f"Tracker Warning - Longitude: {longitude}, Latitude: {latitude}, Tracker Name: {tracker_name}")
    locationMessage = {  # Creates json formatted msg
        'tracker_name': tracker_name,
        'longitude': longitude,
        'latitude': latitude
    }
    client.publish("GMMCO/Hub/User/TrackerWarning", json.dumps(locationMessage))  # Publishes msg


def userLock(data):
    if eval(data) == True:
        client.publish("GMMCO/Hub/Lock", "True")
    else:
        client.publish("GMMCO/Hub/Lock", "False")


def lockState(data):
    client.publish("GMMCO/Hub/User/LockState", data)


def pingResponse(topic):  # Function that handles ping responses
    if topic == "User":
        UserProgramInstance.isConnected = "True"
    elif topic == "Camera":
        CameraProgram.isConnected = "True"
    elif topic == "Tracker":
        TrackerProgram.isConnected = "True"
    elif topic == "Lock":
        LockProgram.isConnected = "True"
    elif topic == "Alarm":
        AlarmProgram.isConnected = "True"


def pingRequest(startTime, Programs):  # Functions that handles ping requests
    if int((time.time() - startTime) % 45) == 0:  # Will follow every 45 seconds
        for theProgram in Programs:
            theProgram.isConnected = "False"  # Sets connection status to false for every Program
        client.publish("GMMCO/Hub/PingRequest", "1")
        time.sleep(1)  # Waits to allow messages
        msg = (
                    "Hub:" + UserProgramInstance.isConnected + ":Camera:" + CameraProgram.isConnected + ":Tracker:" + TrackerProgram.isConnected + ":Lock:" + LockProgram.isConnected + ":Alarm:" + AlarmProgram.isConnected)
        logging.info(msg)
        client.publish("GMMCO/Hub/User/Connections", msg)


# Main Program Body
client = mqtt.Client()  # Creats instance of MQTT Client
client.on_connect = on_connect  # Assign on_connect callback
client.on_publish = on_publish  # Assign on_publish callback
client.on_message = on_message  # Assign on_message

UserProgramInstance = UserProgram()  # Creates user Program instance
CameraProgram = Program()  # Creates camera program instance
TrackerProgram = Program()  # Creates tracker program instance
LockProgram = Program()  # Create lock program instance
AlarmProgram = Program()  # Creates alarm program instance
Programs = [UserProgramInstance, CameraProgram, TrackerProgram, LockProgram,
            AlarmProgram]  # Creates a list for all class objects

try:
    client.connect("broker.hivemq.com", 1883)  # Connects to MQTT broker
except Exception as e:
    logging.info(f"Failed to connect to broker: {e}")
    exit(1)  # exits the program

startTime = time.time()  # Variable holding program start time
client.loop_start()  # Starts client loop
time.sleep(1)  # Gives a second for connection to establish
while True:  # Main loop
    pingRequest(startTime, Programs)  # Ping request function
    # if UserProgramInstance.isAuthed == True:



