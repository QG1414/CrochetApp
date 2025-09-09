from AppScripts.helper import *

from kivy.config import Config
Config.set("graphics", "resizable", True)

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.properties import BooleanProperty, StringProperty
from AppScripts.saveSystem import *
from kivy.resources import resource_add_path

from AppScripts.kivy_data.Image_config.image_config import ImageConfig
from AppScripts.kivy_data.Crochet_screen.Crochet_screen import CrochetScreen

class CustomButton(Button):
    confirm = BooleanProperty(False)
    fileName = StringProperty("")

class LoadData(BoxLayout):
    def __init__(self, source, text, del_method, load_method, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None
        
        self.buttonDel = CustomButton(text = "del proj", size_hint_x = 0.2)
        self.buttonDel.fileName = text
        self.buttonDel.bind(on_release = del_method)
        self.add_widget(self.buttonDel)

        self.img = Image(source = resource_path(source), size_hint_x=0.3)
        self.add_widget(self.img)

        self.label = Label(text=text, size_hint_x=0.3)
        self.label.id = "saveName"
        self.add_widget(self.label)

        self.button = CustomButton(text = "load project", size_hint_x = 0.2)
        self.button.fileName = text
        self.button.confirm = True
        self.button.bind(on_release = load_method)
        self.add_widget(self.button)



class MainScreen(Screen):

    unlockImportButton = BooleanProperty(False)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.saveProj = SaveSystem()
        self.saveProj.create_save_folder()
        


    def load_saves(self):
        all_projects = self.saveProj.get_all_paths()
        self.ids.saves.clear_widgets()
        self.ids.projectName.text = ""
        self.unlockImportButton = False

        if len(all_projects) == 0:
            return
        
        self.container = BoxLayout(orientation="vertical", size_hint_y=None)
        self.container.bind(minimum_height = self.container.setter("height"))

        self.ids.saves.add_widget(self.container)

        for proj in all_projects:
            proj_name = proj.split("\\")[-1]
            load_data = LoadData(proj + "\\" + self.saveProj.image_name, proj_name, lambda button: self.del_project(button), lambda buttonLoad: self.load_project(buttonLoad))
            self.container.add_widget(load_data)

    def del_project(self, button):

        if not button.confirm:
            button.confirm = True
            button.text = "Are you sure?"
            return

        self.saveProj.del_save(button.fileName)
        to_del = button.parent
        button.parent.parent.remove_widget(to_del)

        
    
    def load_project(self, button):
        SaveSystem.current_project = button.fileName
        self.manager.current = "crochetScreen"

    def validate_project_name(self, focused):

        if focused:
            return

        projName : str = self.ids.projectName.text

        projName = projName.strip()
        projName = projName.replace(" ", "_")

        if len(projName) == 0:
            return

        if self.saveProj.check_if_directory_exists(projName) == True:
            self.unlockImportButton = False
            return
        
        SaveSystem.current_project = projName
        self.unlockImportButton = True
    

class CrochetMainScreen(App):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def build(self):
        Builder.load_file(resource_path("AppScripts\\kivy_data\\main_kv.kv"))
        screen_manager = ScreenManager()
        screen_manager.add_widget(MainScreen(name="mainScreen"))
        screen_manager.add_widget(ImageConfig(name="Imageconf"))
        screen_manager.add_widget(CrochetScreen(name="crochetScreen"))
        return screen_manager




if __name__ == "__main__":
    if hasattr(sys, '_MEIPASS'):
        resource_add_path((os.path.join(sys._MEIPASS)))

    CrochetMainScreen().run()
