import paho.mqtt.client as mqtt    
import json                      
from datetime import datetime, time
import time
import keyboard

lock_state = True

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.connected_flag = True
        print("Connected successfully! Returned code:", rc)
        client.subscribe("GMMCO/Hub/PingRequest")
        client.subscribe("GMMCO/Hub/Lock")
    else:
        print("Bad connection. Returned code:", rc)

def on_message(client, userdata, msg):
    global lock_state
    try:
        topic = msg.topic
<<<<<<< HEAD
        data = msg.payload.decode
=======
        data = msg.payload.decode()
>>>>>>> main
        
        if msg.topic == "GMMCO/Hub/PingRequest":
            client.publish("GMMCO/Lock/PingResponse", "Pong")
            print("PingPong response sent")
            return
                        
        if msg.topic == "GMMCO/Hub/Lock":
            if data == "True":
                lock_state = True
                send_lock_state(lock_state)
            else:
                lock_state = False
                send_lock_state(lock_state)
        
        else:
            print(topic)

    except json.JSONDecodeError:
        print("Cannot decode data")
    except Exception as e:
        print(f"An error occurred: {e}")

def on_publish(client,userdata,rc):
    print("Message Sent")

def send_lock_state(lock_state):
    print("The Current Lock State Is:", lock_state)
    client.publish("GMMCO/Lock/LockState", str(lock_state))

def auto_lock():
    current_time = datetime.now().time()
    if current_time >= auto_lock_time:
        lock_doors()
        print(f"Automatic Door Locks Engaged {current_time}")

def manual_lock_change():
    global lock_state
    if lock_state == True:
        lock_state = False
    else:
        lock_state = True
    send_lock_state(lock_state)
    
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.on_publish = on_publish
try:
    # Connect to the MQTT broker
    client.connect("broker.hivemq.com", 1883)
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1)

client.loop_start()
while True:
    if keyboard.read_key() == "space":
        manual_lock_change()
        time.sleep(1)
