import paho.mqtt.client as mqtt    
import json                      
from datetime import datetime, time
import time

broker_address = "broker.hivemq.com"
broker_port = 1883

client = mqtt.Client()

topic = "GMMCO/Lock"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.connected_flag = True
        print("Connected successfully! Returned code:", rc)
        client.subscribe("GMMCO/Hub/PingRequest")
    else:
        print("Bad connection. Returned code:", rc)

def on_message(client, userdata, msg):
    try:
        topic = msg.topic
        payload = json.loads(msg.payload.decode("utf-8"))
        
        if msg.topic == "GMMCO/Hub/PingRequest":
            client.publish("GMMCO/PROGRAM/PingResponse", "Pong")
            print("PingPong response sent")
            return
                        
        else:
            lock_instruction = payload.get('lock_instruction')

            if lock_instruction == 'lock':
                lock_doors()
            elif lock_instruction == 'unlock':
                unlock_doors()
            else:
                print(f"Unknown Instruction Received: {lock_instruction}")

    except json.JSONDecodeError:
        print("Cannot decode data")
    except Exception as e:
        print(f"An error occurred: {e}")

def lock_doors():
    print("Doors Locking")
    client.publish(topic, json.dumps({"status": "locked"}))

def unlock_doors():
    print("Doors Unlock Activated")
    client.publish(topic, json.dumps({"status": "unlocked"}))

def auto_lock():
    current_time = datetime.now().time()
    if current_time >= auto_lock_time:
        lock_doors()
        print(f"Automatic Door Locks Engaged {current_time}")

client.on_connect = on_connect
client.on_message = on_message

try:
    # Connect to the MQTT broker
    client.connect("broker.hivemq.com", 1883)
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1)

client.loop_forever()
