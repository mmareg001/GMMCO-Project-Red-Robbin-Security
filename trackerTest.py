#imports
import paho.mqtt.client as mqtt #paho is used for mqtt
import json #json is a type of data, importing it allows python to read it, interpret the data
from datetime import datetime
#code

def on_connect(client, userdata, flags, rc): #function used when the client establishes a connection
    if rc == 0:
        client.connect_flag = True #shows state of connection
        print("connected") #visual output to test
        client.subscribe("owntracks/km/tracker") #look at explanations
    else:
        print("Bad connection, returned code =", rc) #if failed connection gives value description
        
def on_message(client, userdata, msg):
    print("Message received")
    topic = msg.topic #find topic for debugging
    try: #allows testing a block of code and gives error responses
        data = json.loads(msg.payload.decode("utf8")) #utf8 is a file format, decodes so it is can be manipulated
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%hM:%S') #finds the time the tracker update is sent.

        #finding which tracker sent the information
        topic_parts = topic.split('/') #splits topic string by /
        tracker_id = topic_parts[1] if len(topic_parts) > 1 else 'Unknown' #assumes id is second part of string 'owntracks/KM/***'

        print(f"Tracker ID = {tracker_id} | TID = {data.get('tid', 'Unknown')} is currently at {data.get('lat', 'Unknown')}, {data.get('lon', 'Unknown')}, {timestamp}") #prints relevant data
        print(str(data)) #prints all decoded data
    except json.JSONDecodeError: #error handling for json decode error
        print(f"Cannot decode data")
    except Exception as e:  # error handling where e is the Exception, for unknown errors
        print(f"An error occured: {e}") #as Exception is set to e, e can be used to show what the error is

#creating MQTT client instance
client = mqtt.Client() #creating instance of client
client.on_connect = on_connect #assigning function to a method
client.on_message = on_message

try:
    client.connect("broker.hivemq.com", 1883) #connects to the hivemq broker
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1) #exits the program

client.loop_forever() #causes the client to constantly check