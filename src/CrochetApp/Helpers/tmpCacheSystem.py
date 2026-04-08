import os
import shutil
from pathlib import Path
from typing import Final

from PIL.Image import Image
from PIL.ImageFile import ImageFile

from .pathHelper import resource_path


class CacheSystem:

    __CACHENAME: Final[Path] = Path("tmpCache")

    # region SAVE_DATA

    def save_image(self, saveImageName: str, image: ImageFile | Image) -> None:
        self.__create_tmp_cache()
        direct: Path = resource_path(self.__CACHENAME / saveImageName)

        image.save(direct)

    def __create_tmp_cache(self) -> None:
        direct = resource_path(self.__CACHENAME)

        if direct.exists():
            return

        os.mkdir(direct)

    # endregion SAVE_DATA

    # region DEL_DATA

    def del_tmpCache(self) -> None:
        if not resource_path(self.__CACHENAME).exists():
            return

        direct: Path = resource_path(self.__CACHENAME)
        shutil.rmtree(direct)

    # endregion DEL_DATA

    # region GET_PATH

    def get_cache_path(self, elementName: str) -> Path | None:
        direct: Path = resource_path(self.__CACHENAME)

        if not direct.exists():
            return None

        return direct / elementName

    # endregion GET_PATH
