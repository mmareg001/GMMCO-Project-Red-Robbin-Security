import paho.mqtt.client as mqtt
import json, os
import cryptocode
from datetime import date, datetime
import time 

#METHODS FOR MQTT

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client_connected_flag = True #once connected, set the flag to true
        print("Connected with result code " + str(rc))
        client.subscribe("GMMCO/Hub/Alarm/#")  #subscribe to the hub program
        client.subscribe("GMMCO/Hub/PingRequest") #subscibe to request and receive messages from the hub

    else:
        print("Bad connection,returned code = ",rc) #if connection failed
        print("Client disconnected ok")

def on_disconnect(client, userdata, rc):
    print("Client disconnected ok")
    client.connected_flag = False  # Set flag to false if disconnected 
    time.sleep(1)  # Wait before retrying connection 
    client.reconnect()  # Attempt reconnection 

def on_subscribe(client,userdata,mid,qos):
    print("in on subscribe callback result "+str(mid))

def on_message(client, userdata, msg):              #client method to get messages from topic
    print(f"Received message: {msg.payload.decode()} from topic: {msg.topic}")   #prints received messages
    topic = msg.topic
    if topic == "GMMCO/Hub/PingRequest":
        print("Hello")
        PingResponse() #what should this function look like? shpuld it be similar to the request_response function
    else:
        print("Alarm Topic")


#need a function for ping response 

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
client.on_message = on_mmesage
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.connect("broker.hivemq.com", 1883)

client.loop_start()                     #starts a loop that dispatches callback

def request_response():
	global response_received
	response_received = False
	client.publish("GMMCO/Hub/PingRequest")   
	print("Intruder detected! Requesting response from the hub…")
	while True:                                         #if there is intruder, request response from the hub (function)
		if response_received:                      #if response received, send an alert, sound the alarm (stop after 10 secs) and go back to main loop or do nothing and go back to the main loop
			alert_user()
			sound_alarm()
			continue
		else:                                                      #if NO response received, go back to the request response function and do it several times
			print("Waiting for response from hub…")
			time.sleep(3)   #waits 3 seconds until the next loop iteration, does this forever


def alert_user():                                 #alert function
    print("Alert! Alert! There is an intruder! Call the police!")

def sound_alarm():
  #how should I add an mp3 file for the alarm? 