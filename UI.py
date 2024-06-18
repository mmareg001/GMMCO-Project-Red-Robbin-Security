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

# main app
class GMMCO(MDApp):
    username = StringProperty('')
    password = StringProperty('')

    def build_app(self, first=False):
        self.theme_cls.theme_style = 'Dark'
        self.theme_cls.theme_palette = 'BlueGray'
        return Builder.load_file('UX.kv')
    
    def on_start(self):
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                client.connect_flag = True
                client.subscribe('GMMCO/#')
                self.root.ids.main_screen.label.text = 'connected'
            else:
                self.root.ids.main_screen.label.text = 'not connected'
        pass
    
    def login(self):
        pass

    def clear(self):
        print(self.username)
        self.username = ''
        self.password = ''
        print(self.username)
        #self.root.id[username].text = ''
        #elf.root.id[password].text = ''
        #self.root.ids.screen_manager.get_screen('login').ids.username.text = ''
        pass

    def update(self, text):
        self.username = text
        

    def trackLoc(self):
        pass


GMMCO().run()
