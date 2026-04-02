from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import BooleanProperty
from kivy.resources import resource_add_path

from .kivy_data import ImageConfig
from .kivy_data import CrochetScreen

import sys
import os

from .Helpers import resource_path, SaveSystem, CacheSystem

from kivy.config import Config

from pathlib import Path

from .kivy_customElements import LoadData, CustomButton

from typing import Final

Config.set("graphics", "resizable", True)


class MainScreen(Screen):

    unlockImportButton: bool = BooleanProperty(False)

    def __init__(self, saveProj: SaveSystem, **kw) -> None:
        super().__init__(**kw)
        self.saveProj: SaveSystem = saveProj

    def load_saves(self) -> None:
        all_projects: list[Path] = self.saveProj.get_all_paths()
        if all_projects is None:
            return

        self.ids.saves.clear_widgets()
        self.ids.projectName.text = ""
        self.unlockImportButton = False

        if len(all_projects) == 0:
            return

        self.container: BoxLayout = BoxLayout(orientation="vertical", size_hint_y=None)
        self.container.bind(minimum_height=self.container.setter("height"))

        self.ids.saves.add_widget(self.container)

        for proj in all_projects:
            proj_name: str = proj.name
            load_data: LoadData = LoadData(
                self.saveProj.get_thumbnail(proj_name),
                proj_name,
                lambda button: self.del_project(button),
                lambda buttonLoad: self.load_project(buttonLoad),
            )
            self.container.add_widget(load_data)

    def del_project(self, button: CustomButton) -> None:
        if not button.confirm:
            button.confirm = True
            button.text = "Are you sure?"
            return

        self.saveProj.del_save(button.fileName)
        to_del = button.parent
        button.parent.parent.remove_widget(to_del)

    def load_project(self, button: CustomButton) -> None:
        self.saveProj.set_current_project(str(button.fileName))
        self.manager.current = "crochetScreen"

    def validate_project_name(self, focused: bool) -> None:

        if focused:
            return

        projName: str = str(self.ids.projectName.text)

        projName = projName.strip()
        projName = projName.replace(" ", "_")

        if len(projName) == 0:
            return

        if self.saveProj.check_if_directory_exists(projName):
            self.unlockImportButton = False
            return

        self.saveProj.set_current_project(projName)
        self.unlockImportButton = True


class CrochetMainScreen(App):

    __KVFILE: Final[Path] = Path(r"src/CrochetApp/kivy_data/main_kv.kv")

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)

    def build(self) -> ScreenManager:
        Builder.load_file(str(resource_path(self.__KVFILE)))
        saveS: SaveSystem = SaveSystem()
        cacheS: CacheSystem = CacheSystem()
        screen_manager: ScreenManager = ScreenManager()
        screen_manager.add_widget(MainScreen(saveS, name="mainScreen"))
        screen_manager.add_widget(ImageConfig(saveS, cacheS, name="Imageconf"))
        screen_manager.add_widget(CrochetScreen(saveS, cacheS, name="crochetScreen"))
        return screen_manager


if __name__ == "__main__":
    if hasattr(sys, "_MEIPASS"):
        resource_add_path((os.path.join(sys._MEIPASS)))

    CrochetMainScreen().run()
