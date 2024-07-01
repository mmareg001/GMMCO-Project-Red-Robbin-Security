#kivy imports
from kivy.lang import Builder
from kivymd.tools.hotreload.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.screen import MDScreen
from kivymd.uix.card import MDCard
from kivymd.uix.navigationdrawer import *
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield.textfield import *
from kivymd.uix.list import MDListItem
from kivymd.uix.appbar import *
from kivymd.uix.boxlayout import MDBoxLayout
from kivy_garden.mapview import *
from kivymd.uix.button import *
from kivy.properties import *
from kivy.uix.videoplayer import *
from kivymd.uix.dialog import *
from kivymd.uix.expansionpanel import *


#mqtt imports
import paho.mqtt.client as mqtt
import json
from EncryptionCode import *
from functools import *

#============================================================================================

# screen definitions
class LoginScreen(MDScreen):
    pass

class HomeScreen(MDScreen):
    pass

class SettingsScreen(MDScreen):
    pass

class TrackerScreen(MDScreen):
    pass

class CameraScreen(MDScreen):
    pass

class LockScreen(MDScreen):
    pass

class AboutScreen(MDScreen):
    pass

class AccountScreen(MDScreen):
    pass

#==========================================================================================

#==========================================================================================

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.connect_flag = True
        client.subscribe('GMMCO/#')
        status = 'Connected'
    else:
        status = 'Not Connected'
    pass

def on_publish(client, userdata, rc): # method to be ran when a message is published
    print("Message Sent")

def on_message(client, userdata, msg): # method to be ran when a message is recieved
    topic = msg.topic
    print("Message Recieved")
    data = msg.payload.decode()
    if topic == "GMMCO/Hub/Verification": # if the topic is for Verification
        #lData = data
        return data
        # VerificationResponse(msg)
    if topic == "GMMCO/Hub/TrackerWarning":
        tData = data
        return tData
    if topic == "GMMCO/Hub/AlarmRequest":
        aData = data
        return aData
    if topic == "GMMCO/Hub/LockStatus":
        lsData = data
        return lsData
    if topic == "GMMCO/Hub/ConnectedPrograms":
        cData = data
        return data
    if topic == "GMMCO/Hub/PingRequest":
        pData = data
        return pData
    if topic == "GMMCO/Hub/Video":
        viData = data
        return viData

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.on_publish = on_publish

try:
    client.connect('broker.hivemq.com', 1883)
except Exception as e:
    print(f'failed to connect to broker: {e}')
    exit(1)
client.loop_start()
pass

#==========================================================================================

def login(self):
    vData = encryptVar(self.password)
    client.publish("GMMCO/User/Verification", vData)
    if data == True:
        self.approot.ids.navlayout._screen_manager.current = 'home'
    else:
        pass
    
    pass
def clear(self):
    self.username = ''
    self.password = ''
    pass

def update(self, text):
    self.username = text
    

def trackLoc(self):
    self.lati = latitude
    self.long = longitude
    pass

def lock(self):
    pass

def alert(self):
    if aData == True:
        MDDialog(
                MDDialogHeadlineText(
                    text="Discard draft?",
                    halign="left",
                ),
                MDDialogSupportingText(
                    text="This will reset your device to its default factory settings.",
                    halign="left",
                ),
                MDDialogButtonContainer(
                    Widget(),
                    MDButton(
                        MDButtonText(text="Cancel"),
                        style="text",
                    ),
                    MDButton(
                        MDButtonText(text="Discard"),
                        style="text",
                    ),
                    spacing="8dp",
                ),
            ).open()

def player(self):
    videoplayer = VideoPlayer(source = '')
    videoplayer.state = 'play'
    videoplayer.options = {'eos': 'loop'}
    pass

#==========================================================================================
# main app
class GMMCO(MDApp):
    username = StringProperty('')
    password = StringProperty('')
    status = StringProperty('')
    lati = NumericProperty()
    long = NumericProperty()
    lockStatus = StringProperty('')

    def build_app(self, first=False): #assembles the program
        self.theme_cls.theme_style = 'Dark'
        self.theme_cls.theme_palette = 'BlueGray'
        self.login = partial(login, self)
        self.clear = partial(clear, self)
        self.update = partial(update, self)
        self.alert = partial(alert, self)
        self.trackLoc = partial(trackLoc, self)
        self.player = partial(player, self)
        return Builder.load_file('GMMCO/GMMCO-Project/UX.kv')
    
    
    


   


GMMCO().run()
