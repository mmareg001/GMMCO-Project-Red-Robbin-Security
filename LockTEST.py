import paho.mqtt.client as mqtt    
import json                      
from datetime import datetime
import time

broker_address = "broker.hivemq.com"
broker_port = 1883

client = mqtt.Client()

topic = "GMMCO/Lock"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.connected_flag = True
        print("Connected successfully! Returned code:", rc)
        start_pings()
    else:
        print("Bad connection. Returned code:", rc)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode("utf-8"))
        lock_instruction = payload.get('lock_instruction')

        if lock_instruction == 'lock':
            lock_doors()
        elif lock_instruction == 'unlock':
            unlock_doors()
        else:
            print(f"Unknown Instruction Recived: {lock_instruction}")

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

def start_pings():
    try:
        while True:
            time.sleep(60)
            ping_message = {
                'message': 'ping',
                'timestamp': datetime.now().strftime("%d-%m-%Y %H:%M")
        }
            client.publish("GMMCO/Locks/ping",json.dumps(ping_message))
    except KeyboardInterrupt:
        print("Disconnected from Hub")
        client.disconnect()
        client.loop_stop()

# Set callbacks
client.on_connect = on_connect
client.on_message = on_message

# Connect to MQTT Broker
client.connect(broker_address, broker_port)

# Start MQTT loop
client.loop_forever()
