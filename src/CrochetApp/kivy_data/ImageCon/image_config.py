from kivy.uix.screenmanager import Screen
from kivy.graphics import Rectangle, Color
from kivy.properties import BooleanProperty, NumericProperty
from plyer import filechooser
from PIL import Image, ImageFile
from kivy.uix.label import Label
from ...Helpers import SaveSystem, DataNames, CacheSystem
from kivy.core.window import Window
import os
from typing import Final


class ImageConfig(Screen):
    im: ImageFile = None
    rect: Rectangle = None
    isShownMenu: bool = BooleanProperty(False)
    isShownNumbers: bool = BooleanProperty(False)
    isGettingSquare: bool = BooleanProperty(False)
    zoom_level: int = NumericProperty(2)
    rows_number: int = NumericProperty(0)
    cols_number: int = NumericProperty(0)

    __PREVIMGNAME: Final[str] = "PrevImage.jpg"

    def __init__(self, saveProj: SaveSystem, cache: CacheSystem, **kw):
        super().__init__(**kw)
        self.cols_label: list[Label] = []
        self.rows_label: list[Label] = []
        self.saveProj: SaveSystem = saveProj
        self.cache: CacheSystem = cache
        Window.bind(on_request_close=self.clean_on_exit)

    def clean_on_exit(self, *args):
        if self.manager.current != "Imageconf":
            return

        self.clear_screen()
        self.cache.del_tmpCache()

    def clear_screen(self, *args):
        self.ids.preview_image.source = ""
        self.ids.preview_image.reload()
        self.isShownMenu = False
        self.isShownNumbers = False
        self.isGettingSquare = False
        self.zoom_level = 2
        self.clear_labels()

    def clear_labels(self):
        for col in self.cols_label:
            self.ids.labels_layer.remove_widget(col[0])

        for row in self.rows_label:
            self.ids.labels_layer.remove_widget(row[0])

        self.cols_label.clear()
        self.rows_label.clear()

    def create_labels(self):

        self.clear_labels()

        for col in range(1, self.cols_number + 1):
            label = Label(
                text=str(col),
                size_hint=(None, None),
                size=(40, 40),
                halign="center",
                valign="middle",
            )
            label.text_size = label.size
            label.color = (0, 0, 0, 1)
            self.ids.labels_layer.add_widget(label)
            self.cols_label.append((label, col - 1))

        for row in range(2, self.rows_number + 1):
            label = Label(
                text=str(row),
                size_hint=(None, None),
                size=(40, 40),
                halign="center",
                valign="middle",
            )
            label.color = (0, 0, 0, 1)
            label.text_size = label.size
            self.ids.labels_layer.add_widget(label)
            self.rows_label.append((label, row - 1))

    def update_labels(self, *args):

        if self.rows_number == 0 or self.cols_number == 0:
            return

        img = self.ids.preview_image
        norm_w, norm_h = img.norm_image_size
        img_x, img_y = img.pos
        img_w, img_h = img.size

        offset_x = img_x + (img_w - norm_w) / 2
        offset_y = img_y + (img_h - norm_h) / 2

        cell_width = norm_w / self.cols_number

        cell_height = norm_h / self.rows_number

        for label, col in self.cols_label:
            label.size = (cell_width, cell_height)
            label.pos = (
                offset_x + col * cell_width,
                offset_y + (self.rows_number - 1) * cell_height,
            )
            label.font_size = cell_width / 1.3

        for label, row in self.rows_label:
            label.size = (cell_width, cell_height)
            label.pos = (
                offset_x,
                offset_y + (self.rows_number - row - 1) * cell_height,
            )
            label.font_size = cell_width / 1.3

    def import_image(self):
        self.cwd = os.getcwd()
        filechooser.open_file(
            on_selection=self.selected, filters=[["Images", "*.jpg", "*.png", "*.web"]]
        )

    def selected(self, selection):
        if len(selection) == 0:
            return

        self.clear_labels()
        self.im = Image.open(selection[0])
        os.chdir(self.cwd)
        self.cache.save_image(self.__PREVIMGNAME, self.im)
        self.ids.preview_image.source = str(
            self.cache.get_cache_path(self.__PREVIMGNAME)
        )
        self.ids.preview_image.reload()
        self.isShownMenu = True
        self.isShownNumbers = False

    def start_selecting(self):
        self.isGettingSquare = True

    def zoom(self):

        w, h = self.im.size
        img = self.im.crop((0, 0, w / self.zoom_level, h / self.zoom_level))
        self.cache.save_image(self.__PREVIMGNAME, img)
        self.ids.preview_image.reload()

        self.zoom_level += 1
        if self.zoom_level > 4:
            self.zoom_level = 1

    def get_image_size(self):
        if self.im is None:
            return (0, 0)

        return self.ids.preview_image.norm_image_size

    def touch_element(self, touch):
        if not self.isGettingSquare:
            return False

        self.start_pos = touch.pos
        with self.canvas:
            Color(0, 1, 0, 0.3)
            self.rect = Rectangle(pos=touch.pos, size=(1, 1))
        return True

    def touch_element_move(self, touch):
        if not self.isGettingSquare:
            return False

        if self.rect and self.start_pos:
            x1, y1 = self.start_pos
            x2, y2 = touch.pos
            pos = (min(x1, x2), min(y1, y2))
            size = (abs(x1 - x2), abs(y1 - y2))
            self.rect.pos = pos
            self.rect.size = size

        return True

    def touch_element_end(self, touch):
        if not self.isGettingSquare:
            return False

        if self.rect and self.start_pos:
            x1, y1 = self.start_pos
            x2, y2 = touch.pos
            width = round(abs(x1 - x2))
            height = round(abs(y1 - y2))

            zoom_modif = self.zoom_level - 1

            if zoom_modif <= 0:
                zoom_modif = 4

            if width != 0 and height != 0:
                width = width / zoom_modif
                height = height / zoom_modif

                image_width, image_height = self.get_image_size()

                self.cols_number = round(image_width / width)
                self.rows_number = round(image_height / height)

                self.isShownNumbers = True

                self.create_labels()
                self.update_labels()

            self.start_pos = None
            self.canvas.remove(self.rect)

        self.zoom_level = 1
        self.zoom()
        self.isGettingSquare = False

        return True

    def increase_rows(self):
        self.rows_number += 1

        label = Label(
            text=str(self.rows_number),
            size_hint=(None, None),
            size=(40, 40),
            halign="center",
            valign="middle",
        )
        label.color = (0, 0, 0, 1)
        label.text_size = label.size
        self.ids.labels_layer.add_widget(label)
        self.rows_label.append((label, self.rows_number - 1))

        self.update_labels()

    def increase_cols(self):
        self.cols_number += 1

        label = Label(
            text=str(self.cols_number),
            size_hint=(None, None),
            size=(40, 40),
            halign="center",
            valign="middle",
        )
        label.color = (0, 0, 0, 1)
        label.text_size = label.size
        self.ids.labels_layer.add_widget(label)
        self.cols_label.append((label, self.cols_number - 1))

        self.update_labels()

    def decrease_rows(self):

        if self.rows_number == 1:
            return

        self.rows_number -= 1

        if self.cols_number > 0:
            self.ids.labels_layer.remove_widget(self.rows_label.pop(-1)[0])

        if self.rows_number == 1 and self.cols_number != 0:
            for col in self.cols_label:
                self.ids.labels_layer.remove_widget(col[0])
            self.cols_label.clear()
            self.cols_number = 0

        self.update_labels()

    def decrease_cols(self):

        if self.cols_number == 0:
            return

        self.cols_number -= 1

        self.ids.labels_layer.remove_widget(self.cols_label.pop(-1)[0])

        if self.cols_number == 0 and self.rows_number != 0:
            for row in self.rows_label:
                self.ids.labels_layer.remove_widget(row[0])
            self.rows_label.clear()
            self.rows_number = 0

        self.update_labels()

    def save_data(self):
        self.saveProj.save_data(
            self.im,
            {
                DataNames.ROWS: self.rows_number,
                DataNames.COLS: self.cols_number,
                DataNames.CURR_ROW: 1,
                DataNames.DIRECT: -1,
                DataNames.COUNTER: 1,
            },
        )
