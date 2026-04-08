import os
from pathlib import Path
from typing import Final

from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.input.providers.mouse import MouseMotionEvent
from kivy.properties import BooleanProperty, NumericProperty
from kivy.uix.image import Image as KImage
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from PIL import Image
from PIL.ImageFile import ImageFile
from plyer import filechooser

from ...Helpers import CacheSystem, CrochetLoadData, SaveSystem
from ...kivy_customElements import CustomLabel


class ImageConfig(Screen):
    im: ImageFile
    rect: Rectangle = None
    cwd: str
    start_pos: tuple[float, float]

    isShownMenu: bool = BooleanProperty(False)
    isShownNumbers: bool = BooleanProperty(False)
    isGettingSquare: bool = BooleanProperty(False)
    zoom_level: int = NumericProperty(2)
    rows_number: int = NumericProperty(0)
    cols_number: int = NumericProperty(0)

    __PREVIMGNAME: Final[str] = "PrevImage.jpg"
    __IMGTYPES: Final[list[str]] = ["Images", "*.jpg", "*.png", "*.web", "*.jfif"]

    # region INIT

    def __init__(self, saveProj: SaveSystem, cache: CacheSystem, **kw) -> None:
        super().__init__(**kw)
        self.cols_label: list[Label] = []
        self.rows_label: list[Label] = []
        self.saveProj: SaveSystem = saveProj
        self.cache: CacheSystem = cache
        Window.bind(on_request_close=self.clean_on_exit)

    def clean_on_exit(self, *args) -> None:
        if self.manager.current != "Imageconf":
            return

        self.clear_screen()
        self.cache.del_tmpCache()

    def clear_screen(self, *args) -> None:
        self.ids.preview_image.source = ""
        self.ids.preview_image.reload()
        self.isShownMenu = False
        self.isShownNumbers = False
        self.isGettingSquare = False
        self.zoom_level = 2
        self.__clear_labels()

    def __clear_labels(self) -> None:
        for col in self.cols_label:
            self.ids.labels_layer.remove_widget(col[0])

        for row in self.rows_label:
            self.ids.labels_layer.remove_widget(row[0])

        self.cols_label.clear()
        self.rows_label.clear()

    # endregion INIT

    # region CREATE_LABELS

    def create_labels(self) -> None:
        self.__clear_labels()

        self.__create_one_line(1, self.cols_number, self.cols_label)
        self.__create_one_line(2, self.rows_number, self.rows_label)

    def __create_one_line(self, start: int, end: int, save_list: list[Label]) -> None:
        for line in range(start, end + 1):
            label: CustomLabel = CustomLabel(str(line))
            self.ids.labels_layer.add_widget(label)
            save_list.append((label, line - 1))

    def update_labels(self, *args) -> None:
        if self.rows_number == 0 or self.cols_number == 0:
            return

        offset_x, offset_y, cell_width, cell_height = self.__get_labels_pos_data()

        self.__reposition_labels(
            self.cols_label, offset_x, offset_y, cell_width, cell_height, True
        )
        self.__reposition_labels(
            self.rows_label, offset_x, offset_y, cell_width, cell_height, False
        )

    def __reposition_labels(
        self,
        lab_list: list[Label],
        offset_x: float,
        offset_y: float,
        cell_width: float,
        cell_height: float,
        isCol: bool,
    ) -> None:
        def x_posChange(x: int) -> float:
            return x * cell_width if isCol else 0

        def y_posChange(y: int) -> float:
            return (
                (self.rows_number - 1) if isCol else (self.rows_number - y - 1)
            ) * cell_height

        for label, cr in lab_list:
            label.size = (cell_width, cell_height)
            label.pos = (
                offset_x + x_posChange(cr),
                offset_y + y_posChange(cr),
            )
            label.font_size = cell_width / 1.3

    def __get_labels_pos_data(self) -> tuple[float, float, float, float]:
        img: KImage = self.ids.preview_image
        norm_w, norm_h = img.norm_image_size
        img_x, img_y = img.pos
        img_w, img_h = img.size

        offset_x: float = img_x + (img_w - norm_w) / 2
        offset_y: float = img_y + (img_h - norm_h) / 2

        cell_width: float = norm_w / self.cols_number
        cell_height: float = norm_h / self.rows_number

        return (offset_x, offset_y, cell_width, cell_height)

    # endregion CREATE_LABELS

    # region IMPORT_IMAGE

    def import_image(self) -> None:
        self.__switch_location(True)
        filechooser.open_file(
            on_selection=self.__selected,
            filters=[self.__IMGTYPES],
        )

    def __selected(self, selection: list[str]) -> None:
        if len(selection) == 0:
            return

        self.__clear_labels()
        self.__prepare_images(selection[0])
        self.isShownMenu = True
        self.isShownNumbers = False

    def __prepare_images(self, path: str | Path) -> None:
        self.im = Image.open(path)
        self.__switch_location(False)
        self.cache.save_image(self.__PREVIMGNAME, self.im)
        self.ids.preview_image.source = str(
            self.cache.get_cache_path(self.__PREVIMGNAME)
        )
        self.ids.preview_image.reload()

    def __switch_location(self, save: bool) -> None:
        if save:
            self.cwd = os.getcwd()
        elif self.cwd is not None:
            os.chdir(self.cwd)

    # endregion IMPORT_IMAGE

    # region ZOOM

    def zoom(self) -> None:
        self.__zoom_change_image()

        self.zoom_level += 1
        if self.zoom_level > 4:
            self.zoom_level = 1

    def __zoom_change_image(self) -> None:
        w, h = self.im.size
        img = self.im.crop((0, 0, w / self.zoom_level, h / self.zoom_level))
        self.cache.save_image(self.__PREVIMGNAME, img)
        self.ids.preview_image.reload()

    # endregion ZOOM

    # region SELECT_AREA

    def start_selecting(self) -> None:
        self.isGettingSquare = True

    def touch_element(self, touch: MouseMotionEvent) -> bool:
        if not self.isGettingSquare:
            return False

        self.start_pos = touch.pos
        with self.canvas:
            Color(0, 1, 0, 0.3)
            self.rect = Rectangle(pos=touch.pos, size=(1, 1))
        return True

    def touch_element_move(self, touch: MouseMotionEvent) -> bool:
        if not self.isGettingSquare:
            return False

        if self.rect and self.start_pos:
            self.rect.pos, self.rect.size = self.__get_postion_size(
                *self.start_pos, *touch.pos
            )

        return True

    def touch_element_end(self, touch: MouseMotionEvent) -> bool:
        if not self.isGettingSquare:
            return False

        if self.rect and self.start_pos:
            (_, _), (width, height) = self.__get_postion_size(
                *self.start_pos, *touch.pos
            )

            zoom_modif = self.zoom_level - 1 if self.zoom_level != 1 else 4

            if width != 0 and height != 0:
                self.isShownNumbers = True
                self.rows_number, self.cols_number = self.__calculate_rows_cols(
                    width, height, zoom_modif
                )
                self.create_labels()
                self.update_labels()

            self.canvas.remove(self.rect)

        self.zoom_level = 1
        self.zoom()
        self.isGettingSquare = False

        return True

    def __get_postion_size(
        self, x1: float, y1: float, x2: float, y2: float
    ) -> tuple[tuple[float, float], tuple[float, float]]:
        return ((min(x1, x2), min(y1, y2)), (round(abs(x1 - x2)), round(abs(y1 - y2))))

    def __get_image_size(self) -> tuple[float, float]:
        if self.im is None:
            return (0, 0)

        return self.ids.preview_image.norm_image_size

    def __calculate_rows_cols(
        self, width: float, height: float, zoom_modif: int
    ) -> tuple[int, int]:
        width = width / zoom_modif
        height = height / zoom_modif

        image_width, image_height = self.__get_image_size()

        return (round(image_height / height), round(image_width / width))

    # endregion SELECT_AREA

    # region MODIFY_ROWS_COLS

    def change_rows_cols(self, direction: int, isRow: bool) -> None:
        if not self.__rc_in_range(direction, isRow):
            return

        if direction > 0:
            self.__increase_rc(isRow)
        else:
            self.__decrease_rc(isRow)

        self.update_labels()

    def __rc_in_range(self, direction: int, isRow: bool) -> bool:
        return (isRow and self.rows_number + direction >= 1) or (
            not isRow and self.cols_number + direction >= 1
        )

    def __decrease_rc(self, isRow: bool) -> None:
        listToChange: list[Label]
        if isRow:
            self.rows_number -= 1
            listToChange = self.rows_label
        else:
            self.cols_number -= 1
            listToChange = self.cols_label

        tmpLabel: Label = listToChange.pop(-1)[0]
        self.ids.labels_layer.remove_widget(tmpLabel)

    def __increase_rc(self, isRow: bool) -> None:
        listToChange: list[Label]
        if isRow:
            self.rows_number += 1
            listToChange = self.rows_label
        else:
            self.cols_number += 1
            listToChange = self.cols_label

        tmpIndex: int = self.rows_number if isRow else self.cols_number
        label: Label = CustomLabel(str(tmpIndex))
        self.ids.labels_layer.add_widget(label)

        listToChange.append((label, tmpIndex - 1))

    # endregion MODIFY_ROWS_COLS

    def save_data(self) -> None:
        cld: CrochetLoadData = CrochetLoadData()
        cld.rows = self.rows_number
        cld.cols = self.cols_number
        self.saveProj.save_data(
            self.im,
            cld,
        )
