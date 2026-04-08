import os
import shutil
from pathlib import Path
from typing import Final

from PIL.ImageFile import ImageFile

from ..pathHelper import resource_path
from .loadData import CrochetLoadData


class SaveSystem:
    __current_project: str = ""
    __THUMBNAME: Final[str] = "savedInside.png"

    __SAVEFILENAME: Final[str] = "ProjectSave.txt"
    __BASEDIR: Final[Path] = Path("SavedProjects\\")

    # region SAVE_DATA

    def set_current_project(self, newProject: str) -> None:
        self.__current_project = newProject

    def save_data(self, image: ImageFile | None, data: CrochetLoadData) -> None:
        direct: Path = resource_path(self.__BASEDIR / self.__current_project)

        if not direct.exists():
            self.__create_save_folder()

        if isinstance(image, ImageFile):
            self.__save_thumbnail(image)

        with open(resource_path(direct / self.__SAVEFILENAME), "w") as file:
            file.write(str(data))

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

    # endregion SAVE_DATA

    # region GET_PATH_DATA

    def get_thumbnail(self, projectName: str = "") -> Path | None:
        return self.get_full_path(
            self.__THUMBNAME, self.__get_correct_project(projectName)
        )

    def get_full_path(self, elementName: str, projectName: str = "") -> Path | None:
        direct: Path = resource_path(
            self.__BASEDIR / self.__get_correct_project(projectName) / elementName
        )

        if not direct.exists():
            return None

        return direct

    def get_all_paths(self) -> list[Path] | None:
        if not resource_path(self.__BASEDIR).exists():
            return None

        return sorted(
            [
                resource_path(self.__BASEDIR / one_path)
                for one_path in os.listdir(resource_path(self.__BASEDIR))
            ],
            key=lambda x: os.path.getmtime(x / self.__SAVEFILENAME),
            reverse=True,
        )

    def __get_correct_project(self, projectName: str) -> str:
        return self.__current_project if len(projectName) == 0 else projectName

    # endregion GET_PATH_DATA

    # region DEL_DATA

    def del_save(self, projectName: str) -> None:
        if not self.check_if_project_exists(projectName):
            return

        direct = resource_path(self.__BASEDIR / projectName)
        shutil.rmtree(direct)
        left_paths: list[Path] | None = self.get_all_paths()
        if left_paths is None or len(left_paths) == 0:
            shutil.rmtree(resource_path(self.__BASEDIR))

    # endregion DEL_DATA

    # region LOAD_DATA

    def load_data(self) -> CrochetLoadData | None:
        if not self.check_if_project_exists():
            return None

        direct: Path = resource_path(
            self.__BASEDIR / self.__current_project / self.__SAVEFILENAME
        )

        cld: CrochetLoadData = CrochetLoadData()

        with open(direct, "r") as readSave:
            cld.load_data_to_class(readSave.readlines())

        return cld

    # endregion LOAD_DATA

    def check_if_project_exists(self, projectName: str = "") -> bool:
        return resource_path(
            self.__BASEDIR / self.__get_correct_project(projectName)
        ).exists()
