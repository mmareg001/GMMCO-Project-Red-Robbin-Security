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


#mqtt imports
import paho.mqtt.client as mqtt
import json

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

# main app
class GMMCO(MDApp):
    username = StringProperty('')
    password = StringProperty('')
    status = StringProperty('')
    lati = NumericProperty()
    long = NumericProperty()

    def build_app(self, first=False): #assembles the program
        self.theme_cls.theme_style = 'Dark'
        self.theme_cls.theme_palette = 'BlueGray'
        return Builder.load_file('GMMCO/GMMCO-Project/UX.kv')
    
    def on_start(self): #processes that happen before the GUI is launched
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                client.connect_flag = True
                client.subscribe('GMMCO/#')
                self.status = 'Connected'
            else:
                self.status = 'Not Connected'
            pass
        
        client = mqtt.Client()
        client.on_connect = on_connect

        try:
            client.connect('broker.hivemq.com', 1883)
        except Exception as e:
            print(f'failed to connect to broker: {e}')
            exit(1)
        client.loop_start()
        pass
    
    def login(self):
        pass

    def clear(self):
        self.username = ''
        self.password = ''
        pass

    def update(self, text):
       self.username = text
        

    def trackLoc(self):
        pass


GMMCO().run()
