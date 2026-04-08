import os
import sys
from pathlib import Path
from typing import Final

from kivy.app import App
from kivy.config import Config
from kivy.lang import Builder
from kivy.properties import BooleanProperty
from kivy.resources import resource_add_path
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen, ScreenManager

from .Helpers import CacheSystem, SaveSystem, resource_path
from .kivy_customElements import CustomButton, LoadData
from .kivy_data import CrochetScreen, ImageConfig

Config.set("graphics", "resizable", True)


# region START_SCREEN


class MainScreen(Screen):

    unlockImportButton: bool = BooleanProperty(False)

    # region INIT

    def __init__(self, saveProj: SaveSystem, **kw) -> None:
        super().__init__(**kw)
        self.saveProj: SaveSystem = saveProj

    # endregion INIT

    # region LOAD_PROJECTS

    def load_projects(self) -> None:
        self.__clear_screen()

        all_projects: list[Path] | None = self.saveProj.get_all_paths()
        if all_projects is None or len(all_projects) == 0:
            return

        self.__generate_layout(all_projects)

    def __clear_screen(self) -> None:
        self.ids.saves.clear_widgets()
        self.ids.projectName.text = ""
        self.unlockImportButton = False

    def __generate_layout(self, projects: list[Path]) -> None:
        container: BoxLayout = BoxLayout(orientation="vertical", size_hint_y=None)
        container.bind(minimum_height=container.setter("height"))

        self.ids.saves.add_widget(container)

        for proj in projects:
            load_data: LoadData | None = self.__generate_one_loadData(proj.name)
            container.add_widget(load_data)

    def __generate_one_loadData(self, projectName: str) -> LoadData | None:
        tmpPath: Path | None = self.saveProj.get_thumbnail(projectName)

        if tmpPath is None:
            return None

        return LoadData(
            tmpPath,
            projectName,
            lambda button: self.del_project_button(button),
            lambda buttonLoad: self.load_project_button(buttonLoad),
        )

    # endregion LOAD_PROJECTS

    # region BUTTONS

    def del_project_button(self, button: CustomButton) -> None:
        if not button.confirm:
            button.confirm = True
            button.text = "Are you sure?"
            return

        self.saveProj.del_save(button.fileName)
        to_del = button.parent
        button.parent.parent.remove_widget(to_del)

    def load_project_button(self, button: CustomButton) -> None:
        self.saveProj.set_current_project(str(button.fileName))
        self.manager.current = "crochetScreen"

    # endregion BUTTONS

    # region PROJECT_NAME_INPUT

    def validate_project_name(self, focused: bool) -> None:
        if focused:
            return

        projName: str = self.__prepare_proj_name(self.ids.projectName.text)

        if len(projName) == 0:
            self.unlockImportButton = False
            return

        if self.saveProj.check_if_project_exists(projName):
            self.unlockImportButton = False
            return

        self.saveProj.set_current_project(projName)
        self.unlockImportButton = True

    def __prepare_proj_name(self, projName: str) -> str:
        projName = projName.strip()
        return projName.replace(" ", "_")

    # endregion PROJECT_NAME_INPUT


# endregion START_SCREEN

# region MAIN_CLASS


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


# endregion MAIN_CLASS

if __name__ == "__main__":
    if hasattr(sys, "_MEIPASS"):
        resource_add_path((os.path.join(sys._MEIPASS)))

    CrochetMainScreen().run()
