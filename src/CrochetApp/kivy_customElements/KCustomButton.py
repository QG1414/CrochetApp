from kivy.properties import BooleanProperty, StringProperty
from kivy.uix.button import Button


class CustomButton(Button):
    confirm = BooleanProperty(False)
    fileName = StringProperty("")
