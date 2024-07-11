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
from kivymd.uix.snackbar import *
from kivy.uix.widget import Widget

#mqtt imports
import paho.mqtt.client as mqtt
import json
from EncryptionCode import *
from functools import *
import time

#========================================================================================================================================================
# SCREEN DEFINITIONS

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

class DeviceScreen(MDScreen):
    pass

class AccountScreen(MDScreen):
    pass

class DetailScreen(MDScreen):
    pass

#========================================================================================================================================================
# ALL APP FUNCTIONS

def login(self): # login/verification function
    vData = encryptVar(self.password)
    self.client.publish("GMMCO/User/Verification", vData)
    time.sleep(5)
    if self.datal == True:
        self.approot.ids.navlayout._screen_manager.current = 'home'
    pass
def clear(self): # text field clearing function
    self.username = ''
    self.password = ''
    pass

def update(self, text): # text field editing function
    self.username = text
    

def lock(self): # remote locking function
    if self.lockState == 'Unlocked':
        self.client.publish("GMMCO/User/Lock", True)
    else:
        MDSnackbar(MDSnackbarText(text='Already Locked'))
    pass

def unlock(self): # remote unlocking function
    if self.lockState == 'Locked':
        self.client.publish("GMMCO/User/Lock", False)
    else:
        MDSnackbar(MDSnackbarText(text='Already Unlocked'))
    pass

def alert(self): # alarm response function
    MDDialog(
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
                style="outlined",
                on_release= lambda x: self.dialog.dismiss(),
            ),
            MDButton(
                MDButtonText(text="Alert"),
                style="outlined",
                on_release= lambda x: self.dialog.dismiss(),
            ),
            spacing="8dp",
            
        ),
    ).open()

def usernameBox(self):
    MDDialog(       
        MDDialogHeadlineText(
            text="Enter new username",
            halign="left",
        ),
        MDDialogContentContainer(
            MDTextField(
                MDTextFieldHintText(
                    text = 'new username'
                ),
            ),
        ),
        MDDialogButtonContainer(
            Widget(),
            MDButton(
                MDButtonText(text = 'Change'),
                style = 'outlined',
                on_release = self.changeUsername,
            ),
            MDButton(
                MDButtonText(text = 'Close'),
                style = 'outlined',
                on_release = self.closeDialog,
            ),
        ),   
    ).open()

def passwordBox(self):
    MDDialog(   
        MDDialogHeadlineText(
            text="Enter new password",
            halign="left",
        ),
        MDDialogContentContainer(
            MDTextField(
                MDTextFieldHintText(
                    text = 'new password',
                    on_text = self.text,
                ),
            ),
        ),
        MDDialogButtonContainer(
            Widget(),
            MDButton(
                MDButtonText(text = 'Change'),
                style = 'outlined',
                on_release = self.changePassword,
            ),
            MDButton(
                MDButtonText(text = 'Close'),
                style = 'outlined',
                on_release = self.closeDialog,
            ),
        ),  
    ).open()

def getUsername(self, *args):
    pass

def changeUsername(self, instance):
    user_input = self.dialog.content_cls.text
    print("User input:", user_input)
    self.close_dialog()
    pass

def changePassword(self, instance):
    pass

def closeDialog(self, instance):
    self.dialog = None

def player(self):
    videoplayer = VideoPlayer(source = '')
    videoplayer.state = 'play'
    videoplayer.options = {'eos': 'loop'}
    pass

#========================================================================================================================================================
# MAIN APP

class GMMCO(MDApp):
    # dynamic variables used in the app
    username = StringProperty('')
    password = StringProperty('')
    status = StringProperty('')
    cLocation = StringProperty('')
    lati = NumericProperty()
    long = NumericProperty()
    lockState = StringProperty('')
    statusU = StringProperty('')
    statusC = StringProperty('')
    statusT = StringProperty('')
    statusL = StringProperty('')
    statusA = StringProperty('')
    dialog = None
    newUsername = StringProperty('')
    newPassword = StringProperty('')

#========================================================================================================================================================
# MQTT FUNCTIONS

    def on_connect(self, client, userdata, flags, rc): # method to connect and aheck connection
        if rc == 0:
            self.client.connect_flag = True
            self.client.subscribe('GMMCO/Hub/#')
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
        print(data)
        if topic == "GMMCO/Hub/Verification": # user verification
            print(data)
            self.datal = eval(data)
            
        elif topic == "GMMCO/Hub/User/TrackerWarning":
            data = json.loads(data)
            self.cLocation = data.get('tracker_name')
            self.lati = data.get('latitude')
            self.long = data.get('longitude')
        
        elif topic == "GMMCO/Hub/User/IntruderDetected": # get notification of alarm being triggered
            if eval(data) == True:
                self.alert()
            
        elif topic == "GMMCO/Hub/User/LockState":
            self.lockState = 'Locked' if eval(data) == True else 'Unlocked'
        
        elif topic == "GMMCO/Hub/PingRequest": # ping the hub to indicate app is running
            self.client.publish("GMMCO/User/PingResponse", 2)
        
        elif topic == "GMMCO/Hub/Video":
            viData = data
            return viData
        
        elif topic == "GMMCO/Hub/User/Connections": #check connection status of devices
            self.Connections = data.split(":")
            self.statusU = self.Connections[0] + ' : ' + 'Connected' if self.Connections[1] == 'True' else self.Connections[0] + ' : ' + 'Not Connected'
            self.statusC = self.Connections[2] + ' : ' + 'Connected' if self.Connections[3] == 'True' else self.Connections[2] + ' : ' + 'Not Connected'
            self.statusT = self.Connections[4] + ' : ' + 'Connected' if self.Connections[5] == 'True' else self.Connections[4] + ' : ' + 'Not Connected'
            self.statusL = self.Connections[6] + ' : ' + 'Connected' if self.Connections[7] == 'True' else self.Connections[6] + ' : ' + 'Not Connected'
            self.statusU = self.Connections[8] + ' : ' + 'Connected' if self.Connections[9] == 'True' else self.Connections[8] + ' : ' + 'Not Connected'
        else:
            print("Unhandled topic:", topic) # prints the topic, this is for debugging
        

#========================================================================================================================================================
# APPLICATION BUILDER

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
        self.client.loop_start() #mqtt loop start
        pass

        #partial definitions of all app functions
        self.sm = MDScreenManager()
        self.theme_cls.theme_style = 'Dark'
        self.theme_cls.theme_palette = 'BlueGray'
        self.login = partial(login, self)
        self.clear = partial(clear, self)
        self.update = partial(update, self)
        self.alert = partial(alert, self)
        #self.trackLoc = partial(trackLoc, self)
        self.player = partial(player, self)
        self.lock = partial(lock, self)
        self.unlock = partial(unlock, self)
        self.changeUsername = partial(changeUsername, self)
        self.changePassword = partial(changePassword, self)
        self.usernameBox = partial(usernameBox, self)
        self.passwordBox = partial(passwordBox, self)
        self.closeDialog = partial(closeDialog, self)

        return Builder.load_file('GMMCO/GMMCO-Project/UX.kv')
    
    

GMMCO().run()
