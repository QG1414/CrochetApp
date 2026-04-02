import os
from enum import Enum
import shutil
from .pathHelper import resource_path
from pathlib import Path
from PIL.ImageFile import ImageFile
from typing import Final


class DataNames(Enum):
    ROWS = "rows"
    COLS = "cols"
    CURR_ROW = "currentRow"
    DIRECT = "directory"
    COUNTER = "counter"


class SaveSystem:
    __current_project: str = ""
    __THUMBNAME: Final[str] = "savedInside.png"

    __SAVEFILENAME: Final[str] = "ProjectSave.txt"
    __BASEDIR: Final[Path] = Path("SavedProjects\\")

    def __create_save_folder(self) -> None:
        direct: Path = resource_path(self.__BASEDIR / self.__current_project)

        if direct.exists():
            raise Exception("Save folder with this name already exists")

        os.makedirs(direct)

    def __save_thumbnail(self, image: ImageFile) -> None:
        direct: Path = resource_path(
            self.__BASEDIR / self.__current_project / self.__THUMBNAME
        )
        image.save(direct)

    def save_data(self, image: ImageFile, data: dict) -> None:
        direct: Path = resource_path(self.__BASEDIR / self.__current_project)

        if not direct.exists():
            self.__create_save_folder()

        if isinstance(image, ImageFile):
            self.__save_thumbnail(image)

        with open(resource_path(direct / self.__SAVEFILENAME), "w") as file:
            data_to_save: str = f"""{data[DataNames.ROWS]}
{data[DataNames.COLS]}
{data[DataNames.CURR_ROW]}
{data[DataNames.DIRECT]}
{data[DataNames.COUNTER]}
"""

            file.write(data_to_save)

    def get_thumbnail(self, projectName: str = None) -> Path:
        if not isinstance(projectName, str):
            projectName = self.__current_project
        return self.get_full_path(self.__THUMBNAME, projectName)

    def get_full_path(self, elementName: str, projectName: str = None) -> Path:
        if not isinstance(projectName, str):
            projectName = self.__current_project

        direct: Path = resource_path(self.__BASEDIR / projectName / elementName)

        if not direct.exists():
            return None

        return direct

    def get_all_paths(self) -> list[Path] | None:
        if not resource_path(self.__BASEDIR).exists():
            return None

        return [
            resource_path(self.__BASEDIR / one_path)
            for one_path in os.listdir(resource_path(self.__BASEDIR))
        ]

    def check_if_directory_exists(self, projectName: str = None) -> bool:
        if not isinstance(projectName, str):
            projectName = self.__current_project
        return resource_path(self.__BASEDIR / projectName).exists()

    def del_save(self, projectName: str) -> None:
        if not self.check_if_directory_exists(projectName):
            return

        direct = resource_path(self.__BASEDIR / projectName)
        shutil.rmtree(direct)
        left_paths: list[Path] = self.get_all_paths()
        if left_paths is None or len(left_paths) == 0:
            shutil.rmtree(resource_path(self.__BASEDIR))

    def load_data(self) -> dict[DataNames, int]:
        if not self.check_if_directory_exists():
            return

        direct: Path = resource_path(
            self.__BASEDIR / self.__current_project / self.__SAVEFILENAME
        )
        data_keys: list[DataNames] = [
            DataNames.ROWS,
            DataNames.COLS,
            DataNames.CURR_ROW,
            DataNames.DIRECT,
            DataNames.COUNTER,
        ]
        loaded_data: dict[DataNames, int] = {}
        with open(direct, "r") as readSave:
            for index, ld in enumerate(readSave.readlines()):
                loaded_data.setdefault(data_keys[index], int(ld))
        return loaded_data

    def set_current_project(self, newProject: str) -> None:
        self.__current_project = newProject
