import paho.mqtt.client as mqtt
import json
import cryptocode # library for encoding/decoding

password = "hi" # temp password before database

def on_connect(client, userdata, flags, rc): #function used when the client establishes a connection
    if rc == 0:
        client.connect_flag = True #shows state of connection
        print("connected") # visual output to test connection
        client.subscribe("GMMCO/#") # subscribes to all GMMCO topics, due to it being the hub and most likely to interact on each topic
    else:
        print("Bad connection, returned code =", rc) #if failed connection gives value description

def on_message(client, userdata, msg): # on message method, runs function depending on topic
    print("Message received")
    topic = msg.topic #find topic for debugging
    if topic == "GMMCO/User/Password": # checks the topic and follows depending on what it is 
        verify_password(client,userdata,msg) # runs the verify password function
    else:
        print(topic) # prints the topic, this is for debugging


def verify_password(client, userdata, msg): # verify password function
    data = msg.payload.decode() # decodes the msg
    data = cryptocode.decrypt(data, "GMMCO") # decrypts the msg from its encoded state (seperate to the payload decode)
    if password == data: # compares the msg to the password
        client.publish("GMMCO/Hub/Verification", True) # sends true if the same
    else:
        client.publish("GMMCO/Hub/Verification", False) # sends false if not the same


def on_publish(client,userdata,rc): # on publish method, for checking
    print("Message sent")

client = mqtt.Client() # creates instance client
client.on_connect = on_connect # assigns on_connect
client.on_publish = on_publish # assings on_publish
client.on_message = on_message # assigns on_message

try:
    client.connect("broker.hivemq.com", 1883) #connects to the hivemq broker
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1) #exits the program

client.loop_forever()