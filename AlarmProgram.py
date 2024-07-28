import paho.mqtt.client as mqtt
import json, os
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
        client.subscribe("GMMCO/Hub/Alarm/#")  #subscribe to the hub program and all the alarm topics
        client.subscribe("GMMCO/Hub/PingRequest") #subscibe to request and receive messages from the hub
        client.subscribe("GMMCO/Hub/AlarmResponse")

    else:
        print("Bad connection, returned code = ", rc) #if connection failed
        print("Client disconnected ok")

def on_disconnect(client, userdata, rc):
    print("Client disconnected ok")
    global client_connected_flag 
    client_connected_flag = False  # Set flag to false if disconnected 
    time.sleep(2)  # Wait before retrying connection 
    client.reconnect()  # Attempt reconnection 

def on_subscribe(client, userdata, mid, qos):
    print("in on subscribe callback result " + str(mid))

def on_message(client, userdata, msg):              #client method to get messages from topic
    global userResponse, response_received
    print(f"Received message: {msg.payload.decode()} from topic: {msg.topic}")   #prints received messages
    topic = msg.topic
    if topic == "GMMCO/Hub/PingRequest":                # request response from the hub
        print("Hello")
        client.publish("GMMCO/Alarm/PingResponse")             #send response to the hub
    elif topic == "GMMCO/Hub/AlarmResponse":                    #request response from the hub on how the user would like to handle the sitatuion when an intruder is detected
        data = msg.payload.decode()
        response_received = True
        if data == "True":
            start_alarm()
            alert_user()
            sound_alarm()
        else:
            print("Disarmed")
    elif topic == "GMMCO/Hub/AlarmControl":                     #allows the user to start and stop the alarm on their own
        command = msg.payload.decode()
        if command == "start":
            start_alarm()
            sound_alarm()
        elif command == "stop":
            stop_alarm()
    else:
        print("Alarm Topic") 

def on_publish(client, userdata, mid):                          #callback whenever a message is successfully published
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"Data published at {current_time}\n")                #prints out the time and date that the message was published
    print(f"Published message ID: {mid}")

# FUNCTIONS FOR THE PROGRAM

#simulating the intruder
def simulate_intruder():
    global intruder_detected

    while True:
        var = random.randint(47, 50)
        if var == 47:


            intruder_detected = True
            request_response()
            break                       #exit loop once intruder is detected 
        else:
            print("No Intruder Detected")
            time.sleep(3)     #waits 3 seconds before checking again

#reacting to an intruder situation
def request_response():
    global response_received, userResponse, alarm_running
    response_received = False
    for x in range(5):  # if there is intruder, request response from the hub 
        startTime = time.time()
        client.publish("GMMCO/Alarm/IntruderDetected", True)
        print("Intruder detected! Requesting response from the hub…")
        if response_received:  # if response received, send an alert, sound the alarm (stop after 10 secs) and go back to main loop or do nothing and go back to the main loop
            return 0#if there iw no response after 5 messages have been sent then start the alarm automatically
        else:  # if NO response received, go back to the request response function and do it several times
            print("Waiting for response from the hub…")
            while time.time() - startTime < 3: # waits 3 seconds until the next loop iteration, does this forever
                continue
    start_alarm()
    alert_user()
    sound_alarm()


#alert function
def alert_user():  
    print("Alert! Alert! There is an intruder! Call the police!")

#fuctions for sounding the alarm
def sound_alarm():
    global alarm_running
    start_time = time.time()     #record the start time
    while alarm_running == True:
        try:
            playsound('alarm2.wav')
        except Exception as e:                                      #exception handling to avoid error such as an empty file or unsupported format
            print(f"An error occurred: {e}")
        elapsed_time = time.time() - start_time

        if elapsed_time >= 300:    #if 5 minutes pass and the user hasn't manually stopped the alarm then it stops on its own
            stop_alarm()     

def start_alarm():
    global alarm_running
    alarm_running = True
    print("The alarm has started")

def stop_alarm():
    global alarm_running
    alarm_running = False
    print("The alarm has stopped")

client = mqtt.Client()  # Correct instantiation
client.on_publish = on_publish
client.on_message = on_message  # Corrected spelling
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.connect("broker.hivemq.com", 1883)

client.loop_start()  # starts a loop that dispatches callback
#calling all the alarm program functions

while True:
    simulate_intruder()
