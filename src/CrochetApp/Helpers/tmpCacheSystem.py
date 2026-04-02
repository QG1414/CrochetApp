import os
import shutil
from .pathHelper import resource_path
from pathlib import Path
from PIL.ImageFile import ImageFile
from typing import Final


class CacheSystem:

    __CACHENAME: Final[Path] = Path("tmpCache")

    def __create_tmp_cache(self) -> None:
        direct = resource_path(self.__CACHENAME)

        if direct.exists():
            return

        os.mkdir(direct)

    def del_tmpCache(self) -> None:
        if not resource_path(self.__CACHENAME).exists():
            return

        direct: Path = resource_path(self.__CACHENAME)
        shutil.rmtree(direct)

    def save_image(self, saveImageName: str, image: ImageFile) -> None:
        self.__create_tmp_cache()
        direct: Path = resource_path(self.__CACHENAME / saveImageName)

        image.save(direct)

    def get_cache_path(self, elementName: str) -> Path:
        direct: Path = resource_path(self.__CACHENAME)

        if not direct.exists():
            return None

        return direct / elementName
