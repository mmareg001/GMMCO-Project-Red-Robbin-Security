import paho.mqtt.client as mqtt
import json
import cryptocode

def on_connect(client, userdata, flags, rc): #function used when the client establishes a connection
    if rc == 0:
        client.connect_flag = True #shows state of connection
        print("connected") #visual output to test
        client.subscribe("GMMCO/Hub/#")
        userIn = int(input("Please enter 1 to password verify "))
        if userIn == 1: 
            VerifyPassword(client, userdata, rc)
    else:
        print("Bad connection, returned code =", rc) #if failed connection gives value description

def VerifyPassword(client,userdata, rc):
    client.publish("GMMCO/Password", EncryptPassword())

def EncryptPassword():
    UserPass = input("Type your password ")
    UserPass = cryptocode.encrypt(UserPass, "GMMCO")
    return UserPass

def VerificationResponse(msg):
    data = eval(msg.payload.decode())
    if data == True:
        print("Login Succesful")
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

try:
    client.connect("broker.hivemq.com", 1883) #connects to the hivemq broker
    print("Hello")
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1) #exits the program


client.loop_forever()