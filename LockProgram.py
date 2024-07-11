import paho.mqtt.client as mqtt    
import json                      
from datetime import datetime, time
import time
import keyboard
from pynput import keyboard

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
        data = json.loads(msg.payload.decode("utf-8"))
        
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

def send_lock_state(lock_state):
    client.publish("GMMCO/Lock/LockState", str(lock_state))

def auto_lock():
    current_time = datetime.now().time()
    if current_time >= auto_lock_time:
        lock_doors()
        print(f"Automatic Door Locks Engaged {current_time}")

def on_press(space):
    global lock_state
    try:
        if lock_state == True:
            lock_state = False
        else:
            lock_state = True
        send_lock_state(lock_state)
    except AttributeError:
        print('special key {0} pressed'.format(key))


client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

listener = keyboard.Listener(on_press=on_press)

try:
    # Connect to the MQTT broker
    client.connect("broker.hivemq.com", 1883)
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1)

client.loop_start()
while True:
    try:
        print(keyboard.read_key())
    except Exception as e:
        print(f"Failed to connect to broker: {e}")
        exit(1) #exits the program