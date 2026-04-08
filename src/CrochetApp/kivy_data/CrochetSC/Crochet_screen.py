from pathlib import Path
from typing import Final

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.properties import NumericProperty
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from PIL import Image as pil_im

from ...Helpers import (
    BrightnessTypes,
    CacheSystem,
    CrochetLoadData,
    SaveSystem,
    c_img_bright,
)
from ...kivy_customElements import CrochetColLabel, CrochetCustomImage, CrochetRowLabel


class CrochetScreen(Screen):

    direction = NumericProperty(-1)
    simple_counter = NumericProperty(1)

    TMP_PART_NAME: Final[str] = "Part{}.png"
    loaded_data: CrochetLoadData

    # region INIT

    def __init__(self, saveProj: SaveSystem, cache: CacheSystem, **kw) -> None:
        super().__init__(**kw)
        self.saveProj: SaveSystem = saveProj
        self.cache: CacheSystem = cache

        self.cells: list[Image] = list()
        self.col_labels: list[Label] = list()
        self.row_labels: list[Label] = list()
        Window.bind(on_key_up=self.key_up)
        Window.bind(on_request_close=self.save_on_exit)
        Window.bind(on_move=self.on_window_resize)

    def save_on_exit(self, *args) -> None:
        if self.manager.current != "crochetScreen":
            return

        self.loaded_data.direct = self.direction
        self.loaded_data.counter = self.simple_counter
        self.saveProj.save_data(None, self.loaded_data)
        self.cache.del_tmpCache()
        self.__clear_data()

    def __clear_data(self) -> None:
        self.ids.imageMap.clear_widgets()
        self.ids.colLabelMap.clear_widgets()
        self.ids.rowLabelMap.clear_widgets()
        self.cells.clear()
        self.col_labels.clear()
        self.row_labels.clear()

    # endregion INIT

    # region LOAD

    def load_data(self) -> None:
        self.__clear_data()

        tmpLoad: CrochetLoadData | None = self.saveProj.load_data()

        if tmpLoad is None:
            return

        self.loaded_data = tmpLoad

        self.__assign_load_values()
        self.project_files_generation()
        self.__create_labels()

        Clock.schedule_once(self.on_window_resize, 0)

    def __assign_load_values(self) -> None:
        self.direction = self.loaded_data.direct
        self.simple_counter = self.loaded_data.counter

        self.ids.colLabelMap.rows = self.loaded_data.rows
        self.ids.rowLabelMap.cols = self.loaded_data.cols
        self.ids.imageMap.rows = self.loaded_data.rows

    def __create_labels(self) -> None:
        for i in range(self.loaded_data.cols):
            element_label = CrochetColLabel(i)
            self.col_labels.append(element_label)
            self.ids.rowLabelMap.add_widget(element_label)

        for i in range(self.loaded_data.rows):
            element_label = CrochetRowLabel(i)
            self.row_labels.append(element_label)
            self.ids.colLabelMap.add_widget(element_label)
            self.__add_new_image_row(i)

    def __add_new_image_row(self, index: int) -> None:
        dummy: Image = CrochetCustomImage(
            self.cache.get_cache_path(
                self.TMP_PART_NAME.format(index),
            )
        )
        dummy.reload()
        self.ids.imageMap.add_widget(dummy)
        self.cells.append(dummy)

    # endregion LOAD

    # region TMP_FILES_GENERATION

    def project_files_generation(self) -> None:

        checkImg: Path | None = self.saveProj.get_thumbnail()

        if checkImg is None:
            return

        tmp_img = pil_im.open(
            checkImg,
            "r",
        )

        self.aspect_ratio, cell_height = self.__calculate_asp_height(tmp_img)

        pos_y: float = 0
        for i in range(self.loaded_data.rows):
            self.__generate_one_crop(i, tmp_img, pos_y, cell_height)
            pos_y += cell_height

    def __calculate_asp_height(self, tmp_img: Image) -> tuple[float, float]:
        return (
            (tmp_img.width / tmp_img.height),
            (tmp_img.height / self.loaded_data.rows),
        )

    def __generate_one_crop(
        self, index: int, tmp_img: Image, pos_y: float, cell_height: float
    ) -> None:
        cropped_part = tmp_img.crop((0, pos_y, tmp_img.width, pos_y + cell_height))
        self.cache.save_image(
            self.TMP_PART_NAME.format(index),
            (
                c_img_bright(cropped_part, BrightnessTypes.INACTIVE)
                if index != (self.loaded_data.curr_row - 1)
                else cropped_part
            ),
        )

    # endregion TMP_FILES_GENERATION

    # region MOVE_LINE

    def key_up(self, *args) -> None:
        if isinstance(args, tuple):
            code = args[2]
            if code == 82:
                self.move_line(-1)
            elif code == 81:
                self.move_line(1)

    def move_line(self, dir: int = 1) -> None:
        if (
            self.loaded_data.curr_row + dir > self.loaded_data.rows
            or self.loaded_data.curr_row + dir <= 0
        ):
            return

        oldRow: int = self.loaded_data.curr_row - 1

        self.__activateDeactivateLine(oldRow, BrightnessTypes.INACTIVE)
        self.__activateDeactivateLine(oldRow + dir, BrightnessTypes.ACTIVE)

        self.direction = -self.direction
        self.loaded_data.curr_row += dir

    def __activateDeactivateLine(self, linePos: int, bt: BrightnessTypes) -> None:
        tmpPath: Path | None = self.cache.get_cache_path(
            self.TMP_PART_NAME.format(linePos),
        )

        if tmpPath is None:
            return

        with pil_im.open(
            tmpPath,
            "r",
        ) as img:
            self.cache.save_image(
                self.TMP_PART_NAME.format(linePos),
                c_img_bright(img, bt),
            )
            self.cells[linePos].reload()

    # endregion MOVE_LINE

    # region RESIZE_WINDOW_LABELS

    def on_window_resize(self, *args) -> None:
        if (
            not hasattr(self, "loaded_data")
            or self.loaded_data.rows == 0
            or self.loaded_data.cols == 0
        ):
            return

        self.ids.baseMap.width, self.ids.baseMap.height = self.__cal_crochet_size(
            self.ids.imageMapMainElement.width, self.ids.imageMapMainElement.height
        )
        self.__update_labels()

    def __cal_crochet_size(
        self, maxWidth: float, maxHeight: float
    ) -> tuple[float, float]:
        padding: float = 20.0
        new_width: float = 0.0
        new_height: float = 0.0

        if maxHeight * self.aspect_ratio < maxWidth:
            new_height = maxHeight
            new_width = maxHeight * self.aspect_ratio
        else:
            new_width = maxWidth
            new_height = maxWidth * (1.0 / self.aspect_ratio)

        new_width = new_width if padding >= new_width else new_width - padding
        new_height = new_height if padding >= new_height else new_height - padding

        return (new_width, new_height)

    def __update_labels(self, *args) -> None:
        for label in self.col_labels:
            label.font_size = self.ids.baseMap.width / self.loaded_data.cols * 0.6723

        for label in self.row_labels:
            label.font_size = self.ids.baseMap.height / self.loaded_data.rows * 0.6723

        row_size = self.ids.rowLabelMap.size_hint[1]
        img_size = self.ids.imageMap.size_hint[1]
        padding = self.ids.baseMap.height * (row_size / (row_size + img_size))

        self.ids.colLabelMap.padding = (
            0,
            padding,
            0,
            0,
        )

    # endregion RESIZE_WINDOW_LABELS
