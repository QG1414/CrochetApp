from collections.abc import Callable
from pathlib import Path

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.label import Label

from .KCustomButton import CustomButton


class LoadData(BoxLayout):
    def __init__(
        self,
        sourceS: Path,
        text: str,
        del_method: Callable,
        load_method: Callable,
        **kwargs
    ) -> None:
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None

        self.buttonDel = CustomButton(text="del proj", size_hint_x=0.2)
        self.buttonDel.fileName = text
        self.buttonDel.bind(on_release=del_method)
        self.add_widget(self.buttonDel)

        self.img = Image(source=str(sourceS), size_hint_x=0.3)
        self.add_widget(self.img)

        self.label = Label(text=text, size_hint_x=0.3)
        self.label.id = "saveName"
        self.add_widget(self.label)

        self.button = CustomButton(text="load project", size_hint_x=0.2)
        self.button.fileName = text
        self.button.confirm = True
        self.button.bind(on_release=load_method)
        self.add_widget(self.button)
