import paho.mqtt.client as mqtt
import json
from EncryptionCode import *
import time

def on_connect(client, userdata, flags, rc): #function used when the client establishes a connection
    if rc == 0:
        client.connect_flag = True #shows state of connection
        print("connected") #visual output to test
        client.subscribe("GMMCO/Hub/")
    else:
        print("Bad connection, returned code =", rc) #if failed connection gives value description

def VerificationResponse(msg):
    data = eval(msg.payload.decode())
    if data == True:
        global verified
        print("Login Succesful")
        verified = True
    else:
        print("Login Unsuccesful")

def on_publish(client, userdata, rc): # method to be ran when a message is published
    print("Message Sent")

def on_message(client, userdata, msg): # method to be ran when a message is recieved
    topic = msg.topic
    print("Message Recieved")
    if topic == "GMMCO/Hub/Verification": # if the topic is for Verification
        VerificationResponse(msg)
    else:
        return

#main

client = mqtt.Client()
client.on_connect = on_connect
client.on_publish = on_publish
client.on_message = on_message
verified = False

try:
    client.connect("broker.hivemq.com", 1883) #connects to the hivemq broker
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1) #exits the program

client.loop_start()
while verified == False:
    client.publish("GMMCO/Hub/VerificationResponse", "True")
    time.sleep(10)
#    time.sleep(1)
#    client.publish("GMMCO/User/Verification", encryptVar(input("Enter Password")))
#    time.sleep(1)
#    print(verified)
#print("Main Menu")
#client.loop_stop()