from kivy.uix.button import Button
from kivy.properties import BooleanProperty, StringProperty


class CustomButton(Button):
    confirm = BooleanProperty(False)
    fileName = StringProperty("")
