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
import time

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


def login(self):
    vData = encryptVar(self.password)
    self.client.publish("GMMCO/User/Verification", vData)
    time.sleep(5)
    if self.datal == True:
        self.approot.ids.navlayout._screen_manager.current = 'home'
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
    self.dialog = MDDialog(
            MDDialogHeadlineText(
                text="Alarm Triggered",
                halign="left",
            ),
            MDDialogSupportingText(
                text="What do you want to do?",
                halign="left",
            ),
            MDDialogButtonContainer(
                Widget(),
                MDButton(
                    MDButtonText(text="Disarm"),
                    style="text",
                    on_release= self.dialog.close()
                ),
                MDButton(
                    MDButtonText(text="Alert"),
                    style="text",
                    on_release= self.dialog.close() 
                ),
                spacing="8dp",
                
            ),
        )
    self.dialog.open()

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
    dialog = None
    statusU = StringProperty('')
    statusC = StringProperty('')
    statusT = StringProperty('')
    statusL = StringProperty('')
    statusA = StringProperty('')

#==========================================================================================    

    def on_connect(self, client, userdata, flags, rc): # method to connect and aheck connection
        if rc == 0:
            self.client.connect_flag = True
            self.client.subscribe('GMMCO/#')
            self.status = 'Connected'
        else:
            self.status = 'Not Connected'
        pass

    def on_publish(self, client, userdata, rc): # method to be ran when a message is published
        print("Message Sent")

    def on_message(self, client, userdata, msg): # method to be ran when a message is recieved
        topic = msg.topic
        print("Message Recieved")
        data = msg.payload.decode()
        if topic == "GMMCO/Hub/Verification": # user verification
            print(data)
            self.datal = data
            
        elif topic == "GMMCO/Hub/TrackerWarning":
            tData = data
            return tData
        elif topic == "GMMCO/Hub/User/IntruderDetected":
            if eval(data) == True:
                self.alert()
            
        elif topic == "GMMCO/Hub/LockStatus":
            lsData = data
            return lsData
        elif topic == "GMMCO/Hub/ConnectedPrograms":
            cData = data
            return cData
        elif topic == "GMMCO/Hub/PingRequest":
            self.client.publish("GMMCO/User/PingResponse", 2)
        
        elif topic == "GMMCO/Hub/Video":
            viData = data
            return viData
        elif topic == "GMMCO/Hub/User/Connections": #check connection status of devices
            self.Connections = data.split(":")
            self.statusU = self.Connections[0] + ' ' + 'Connected' if self.Connections[1] == 'Ture' else 'Not Connected'
            self.statusC = self.Connections[2] + ' ' + 'Connected' if self.Connections[3] == 'Ture' else 'Not Connected'
            self.statusT = self.Connections[4] + ' ' + 'Connected' if self.Connections[5] == 'Ture' else 'Not Connected'
            self.statusL = self.Connections[6] + ' ' + 'Connected' if self.Connections[7] == 'Ture' else 'Not Connected'
            self.statusU = self.Connections[8] + ' ' + 'Connected' if self.Connections[9] == 'Ture' else 'Not Connected'

#==========================================================================================

    def build_app(self, first=False): #assembles the program
        
        self.client = mqtt.Client()
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_publish = self.on_publish

        try:
            self.client.connect('broker.hivemq.com', 1883)
        except Exception as e:
            print(f'failed to connect to broker: {e}')
            exit(1)
        self.client.loop_start()
        pass

        self.sm = MDScreenManager()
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
