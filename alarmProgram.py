import paho.mqtt.client as mqtt
import json, os
import cryptocode
from datetime import date, datetime
import time
import random
from playsound import playsound

#METHODS FOR MQTT

def on_connect(client, userdata, flags, rc):
    global client_connected_flag  #once connected, set the flag to true
    if rc == 0:
        client_connected_flag= True
        print("Connected with result code " + str(rc))
        client.subscribe("GMMCO/Hub/Alarm/#")  #subscribe to the hub program
        client.subscribe("GMMCO/Hub/PingRequest") #subscibe to request and receive messages from the hub

    else:
        print("Bad connection,returned code = ",rc) #if connection failed
        print("Client disconnected ok")

def on_disconnect(client, userdata, rc):
    print("Client disconnected ok")
    global client_connected_flag 
    client_connected_flag = False  # Set flag to false if disconnected 
    time.sleep(1)  # Wait before retrying connection 
    client.reconnect()  # Attempt reconnection 

def on_subscribe(client,userdata,mid,qos):
    print("in on subscribe callback result "+str(mid))

def on_message(client, userdata, msg):              #client method to get messages from topic
    print(f"Received message: {msg.payload.decode()} from topic: {msg.topic}")   #prints received messages
    topic = msg.topic
    if topic == "GMMCO/Hub/PingRequest":
        print("Hello")
        client.publish("GMMCO/Alarm/PingResponse")
    elif topic == "GMMCO/Hub/AlarmResponse"):
	    global userResponse 
	    userResponse = eval(msg.payload.decode()) 
    else:
        print("Alarm Topic")


def on_publish(client, userdata, mid):   #callback whenever a message is successfuly published
    print("Data published \n")
    print("Publised ", mid)


# FUNCIONS FOR THE PROGRAM

#simulating the intruder
def simulate_intruder():
    var = random.randint(1,100)
    if var == 47:
        intruder = True
        request_reponse()
    else:
        intruder = False
        print("No Intruder Detected")


client=mqtt.client()
client.on_publish = on_publish
client.on_message = on_mesage
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.connect("broker.hivemq.com", 1883)

client.loop_start()                     #starts a loop that dispatches callback

def request_response():
	global response_received
	response_received = False

	while True:                                                            #if there is intruder, request response from the hub (function)
        client.publish("GMMCO/Alarm/IntruderDetected", True)
        print("Intruder detected! Requesting response from the hub…")                                    
		if response_received:	 #if response received, send an alert, sound the alarm (stop after 10 secs) and go back to main loop or do nothing and go back to the main loop
			if userResponse:
				alert_user()
				sound_alarm()
			break
		else:                                                      #if NO response received, go back to the request response function and do it several times
			print("Waiting for response from hub…")
			time.sleep(3)   #waits 3 seconds until the next loop iteration, does this forever


def alert_user():                                 #alert function
    print("Alert! Alert! There is an intruder! Call the police!")

#pip install playsound

def sound_alarm():
    try:
        playsound('/path/file.mp3')
    except Exception as e:                                      #exception handling to avoid error such an empty file or unsupported format
        print(f"An error occurred: {e}")

