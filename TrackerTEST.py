import paho.mqtt.client as mqtt
import json
from datetime import datetime
import sqlite3
from math import radians, cos, sin, sqrt, atan2
from geopy.geocoders import Nominatim
import time
#remove logging - easier for debugging

# MQTT callback function for on_connect
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.connected_flag = True
        print("Connected successfully! Returned code:", rc)
    else:
        print("Bad connection. Returned code:", rc)

# Connect to SQLite database & Query to get tracker information
def trackerInfoDatabase(tracker_id):
    conn = sqlite3.connect('trackers.db')
    cursor = conn.cursor()
    cursor.execute('SELECT name, region_center_lat, region_center_lon, radius FROM trackers WHERE id = ?', (tracker_id,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return {
            'name': result[0],
            'region_center_lat': result[1],
            'region_center_lon': result[2],
            'radius': result[3]
        }
    else:
        return None

 # Convert latitude and longitude from degrees to radians
def haversine(lat1, lon1, lat2, lon2):   
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    # Haversine formula to calculate the distance between two points on the Earth's surface
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    r = 6371  # Radius of Earth in kilometers
    return r * c * 1000  # Convert to meters

# Reverse Geocode function will locate the tracker's new location and provide address
def reverseGeocode(lat, lon):
    geolocator = Nominatim(user_agent = "mqtt_tracker" )
    location = geolocator.reverse((lat, lon), exactly_one=True)
    return location.address if location else "Unknown Location"

def on_message(client, userdata, msg):
    print("Message received")
    topic = msg.topic
    try:
        data = json.loads(msg.payload.decode("utf8"))  
        # Decode the JSON message
        tracker_id = topic.split('/')[1] if len(topic.split('/')) > 1 else 'Unknown'
        # Extract tracker ID from the topic
        latitude = data.get('lat')
        longitude = data.get('lon')
        tid = data.get('tid', 'Unknown')  
        # Tracker Identifier from the payload

        if tracker_id == 'Unknown' or latitude is None or longitude is None:
            print("Insufficient data in message")
            return

        # Use the tracker ID to get tracker information from the database
        tracker_info = trackerInfoDatabase(tracker_id)
        if not tracker_info:
            print(f"No tracker info found for ID {tracker_id}")
            return

        # Calculate the distance between the current location and the region center
        distance = haversine(latitude, longitude, tracker_info['region_center_lat'], tracker_info['region_center_lon'])
        within_boundaries = distance <= tracker_info['radius']
        warning_radius = 15  # 15 meters

        print(f"Tracker ID = {tracker_id} | TID = {tid} | Location = ({latitude}, {longitude})")
        print(f"Tracker Name = {tracker_info['name']} | Distance from center = {distance:.2f} meters | Within Boundaries: {within_boundaries}")

        # Respond if the tracker is outside the 15-meter radius
        if distance > warning_radius:
            address = reverseGeocode(latitude, longitude)
            update_time = datetime.now().strftime("%d-%m-%Y %H:%M")
            warning_message = {
                'tracker_id': tracker_id,
                'tid': tid,
                'latitude': latitude,
                'longitude': longitude,
                'distance': distance,
                'message': f'Warning: Tracker {tid} has left the property',
                'address': address,
                'update_time': update_time
            }
            #New location and Time of update added to warning message

            # Publish the warning message to the specified topic
            client.publish(f"owntracks/{tracker_id}/warning", json.dumps(warning_message))
            print(f"Sent warning message: {warning_message}")
    except json.JSONDecodeError:
        print("Cannot decode data")
    except Exception as e:
        print(f"An error occurred: {e}")

# Create MQTT client instance
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

try:
    # Connect to the MQTT broker
    client.connect("broker.hivemq.com", 1883)
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1)

client.loop_start()

try:
    while True:
        time.sleep(60)
        ping_message = {
            'message': 'ping',
            'timestamp': datetime.now().strftime("%d-%m-%Y %H:%M")
        }
        client.publish("owntracks/ping",json.dumps(ping_message))
except KeyboardInterrupt:
    print("Disconnected from Hub")
    client.disconnect()
    client.loop_stop()

