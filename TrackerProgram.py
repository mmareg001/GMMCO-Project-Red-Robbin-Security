import paho.mqtt.client as mqtt
import json
from datetime import datetime
import sqlite3
from math import radians, cos, sin, sqrt, atan2
from geopy.geocoders import Nominatim
import time

# Create MQTT client instance
client = mqtt.Client()

topic = "GMMCO/Tracker"

# MQTT callback function for on_connect
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.connected_flag = True
        print("Connected successfully! Returned code:", rc)
        client.subscribe("GMMCO/Hub/Tracker/#")
        client.subscribe("GMMCO/Hub/PingRequest")
        client.subscribe("owntracks/km/#")
    else:
        print("Bad connection. Returned code:", rc)

# Connect to normalised database
def trackerInfoDatabase(tracker_id):
    conn = sqlite3.connect('GMMCO-Project/trackers.db') #CHANGE THIS DEPENDING ON FILE LOCATION
    cursor = conn.cursor()
    cursor.execute('''
    SELECT id,name,region_center_lat,region_center_lon, radius
    FROM trackers
    WHERE id = ?
    ''', (tracker_id,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            'id': result[0],
            'name': result[1],
            'region_lat': result[2],
            'region_lon': result[3],
            'radius': result[4]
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

# Send a warning message if the tracker goes past the radius
def send_warning_message(tracker_name,longitude,latitude, address):
    update_time = datetime.now().strftime("%d-%m-%Y %H:%M")
    warning_message = {
        'tracker_name': tracker_name,
        'update_time': update_time,
        'message': f'Warning: Tracker {tracker_name} has left the property',
        'longitude': longitude,
        'latitude': latitude,
        'address': f'Current address = {address}'
    }
    client.publish(f"GMMCO/Tracker/{tracker_name}/Warning", json.dumps(warning_message))
    print(f"Sent warning message: {warning_message}")

# Message confirming the tracker is in the right place
def send_home_message(tracker_name):
    home_message = {
        'tracker_name': tracker_name,
        'message': f'{tracker_name} is at home'
    }
    client.publish(f"GMMCO/Tracker/{tracker_name}/Home", json.dumps(home_message))
    print(f"Sent home message: {home_message}")

def on_message(client, userdata, msg):
    global startTime
    print(msg.topic)
    data = json.loads(msg.payload.decode("utf8"))
    print(data)
    try:
        if msg.topic == "GMMCO/Hub/PingRequest":
            client.publish("GMMCO/Tracker/PingResponse", "Pong")
            print("PingPong response sent")
            return
        if int((time.time() - startTime)%10) == 0:
            tracker_id = data.get('tid')
            latitude = data.get('lat')
            longitude = data.get('lon')
            # Tracker Identifier from the payload

            if tracker_id == 'Unknown' or latitude is None or longitude is None:
                print("Insufficient data in message")
                return

            # Use the tracker ID to get tracker information from the database
            tracker_info = trackerInfoDatabase(tracker_id)
            if not tracker_info:
                print(f"No tracker info found for ID {tracker_id}")
                return

            # Calculate the distance between the current location and home
            distance = haversine(latitude, longitude, tracker_info['region_lat'], tracker_info['region_lon'])
            within_boundaries = distance <= tracker_info['radius']

            # Respond if the tracker is outside the radius
            if distance > tracker_info['radius']:
                address = reverseGeocode(latitude, longitude)
                send_warning_message(tracker_info['name'],longitude,latitude,address)
            else:
                send_home_message(tracker_info['name'])

    except json.JSONDecodeError:
        print("Cannot decode data")
    except Exception as e:
        print(f"An error occurred: {e}")

client.on_connect = on_connect
client.on_message = on_message

try:
    # Connect to the MQTT broker
    client.connect("broker.hivemq.com", 1883)
except Exception as e:
    print(f"Failed to connect to broker: {e}")
    exit(1)

startTime = time.time()
client.loop_forever()
