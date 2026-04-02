from kivy.uix.screenmanager import Screen
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.clock import Clock
from ...Helpers import SaveSystem, DataNames, CacheSystem
from PIL import Image as pil_im, ImageEnhance
from kivy.properties import NumericProperty
from kivy.core.window import Window


class CrochetScreen(Screen):

    direction = NumericProperty(-1)
    simple_counter = NumericProperty(1)

    def __init__(self, saveProj: SaveSystem, cache: CacheSystem, **kw):
        super().__init__(**kw)
        self.saveProj: SaveSystem = saveProj
        self.cache: CacheSystem = cache
        self.rows: int = 0
        self.cols: int = 0
        self.current_row: int = 1
        self.cells: list[list[Image]] = list()
        self.col_labels: list[Label] = list()
        self.row_labels: list[Label] = list()
        Window.bind(on_key_up=self.key_up)
        Window.bind(on_request_close=self.save_on_exit)

    def save_on_exit(self, *args):
        if self.manager.current != "crochetScreen":
            return

        self.saveProj.save_data(
            None,
            {
                DataNames.ROWS: self.rows,
                DataNames.COLS: self.cols,
                DataNames.CURR_ROW: self.current_row,
                DataNames.DIRECT: self.direction,
                DataNames.COUNTER: self.simple_counter,
            },
        )
        self.cache.del_tmpCache()
        self.ids.imageMap.clear_widgets()

    def key_up(self, *args):
        if isinstance(args, tuple):
            code = args[2]
            if code == 82:
                self.move_previous_line()
            elif code == 81:
                self.move_next_line()

    def load_data(self):
        self.ids.imageMap.clear_widgets()
        self.cells.clear()
        self.col_labels.clear()
        self.row_labels.clear()

        loaded_data = self.saveProj.load_data()

        self.rows = loaded_data[DataNames.ROWS]
        self.cols = loaded_data[DataNames.COLS]
        self.current_row = loaded_data[DataNames.CURR_ROW]
        self.direction = loaded_data[DataNames.DIRECT]
        self.simple_counter = loaded_data[DataNames.COUNTER]

        self.ids.imageMap.rows = self.rows + 1
        self.ids.imageMap.cols = self.cols + 1

        self.project_generation()

        self.ids.imageMap.add_widget(Widget())

        for i in range(self.cols):
            element_label = Label(text=f"{i+1}")
            self.col_labels.append(element_label)
            self.ids.imageMap.add_widget(element_label)

        for i in range(self.rows):
            dummy = list()
            for j in range(self.cols + 1):
                if j == 0:
                    element_label = Label(text=f"{i+1}")
                    self.row_labels.append(element_label)
                    self.ids.imageMap.add_widget(element_label)
                    continue
                dummy.append(
                    Image(
                        source=str(
                            self.cache.get_cache_path(
                                f"part{i * self.cols + (j-1)}.png",
                            )
                        ),
                        size_hint=(1, 1),
                        allow_stretch=True,
                        keep_ratio=False,
                    )
                )
                dummy[-1].reload()
                self.ids.imageMap.add_widget(dummy[-1])

            if len(dummy) != 0:
                self.cells.append(dummy)

        Clock.schedule_once(self.on_window_resize, 0)

    def project_generation(self):
        tmp_img = pil_im.open(
            self.saveProj.get_thumbnail(),
            "r",
        )

        cell_width = tmp_img.width / self.cols
        cell_height = tmp_img.height / self.rows

        pos_x = 0
        pos_y = 0

        for i in range(self.rows):
            pos_x = 0
            for j in range(self.cols):
                cropped_part = tmp_img.crop(
                    (pos_x, pos_y, pos_x + cell_width, pos_y + cell_height)
                )
                enhancer = ImageEnhance.Brightness(cropped_part)
                darker_image = enhancer.enhance(0.5)
                self.cache.save_image(
                    f"part{i*self.cols+j}.png",
                    (darker_image if i != (self.current_row - 1) else cropped_part),
                )
                pos_x += cell_width
            pos_y += cell_height

    def move_next_line(self):
        if self.current_row == self.rows:
            return

        for col in range(self.cols):
            old_img = pil_im.open(
                self.cache.get_cache_path(
                    f"part{(self.current_row-1) * self.cols + col}.png",
                ),
                "r",
            )
            new_img = pil_im.open(
                self.cache.get_cache_path(
                    f"part{(self.current_row) * self.cols + col}.png",
                ),
                "r",
            )
            enhancer_old = ImageEnhance.Brightness(old_img)
            enhancer_new = ImageEnhance.Brightness(new_img)
            old_img = enhancer_old.enhance(0.5)
            new_img = enhancer_new.enhance(2)
            self.cache.save_image(
                f"part{(self.current_row-1) * self.cols + col}.png",
                old_img,
            )
            self.cache.save_image(
                f"part{(self.current_row) * self.cols + col}.png",
                new_img,
            )
            self.cells[self.current_row - 1][col].reload()
            self.cells[self.current_row][col].reload()

        if self.direction > 0:
            self.direction = -1
        else:
            self.direction = 1

        self.current_row += 1

    def move_previous_line(self):
        if self.current_row == 1:
            return

        self.current_row -= 1

        for col in range(self.cols):
            new_img = pil_im.open(
                self.cache.get_cache_path(
                    f"part{(self.current_row-1) * self.cols + col}.png",
                ),
                "r",
            )
            old_img = pil_im.open(
                self.cache.get_cache_path(
                    f"part{(self.current_row) * self.cols + col}.png",
                ),
                "r",
            )
            enhancer_old = ImageEnhance.Brightness(old_img)
            enhancer_new = ImageEnhance.Brightness(new_img)
            old_img = enhancer_old.enhance(0.5)
            new_img = enhancer_new.enhance(2)
            self.cache.save_image(
                f"part{(self.current_row-1) * self.cols + col}.png",
                new_img,
            )
            self.cache.save_image(
                f"part{(self.current_row) * self.cols + col}.png",
                old_img,
            )
            self.cells[self.current_row - 1][col].reload()
            self.cells[self.current_row][col].reload()

        if self.direction > 0:
            self.direction = -1
        else:
            self.direction = 1

    def on_window_resize(self, *args):
        if self.rows == 0 or self.cols == 0:
            return

        aspect_ratio = self.rows / self.cols

        max_width = self.ids.imageMap.parent.width
        max_height = self.ids.imageMap.parent.height

        if max_width * aspect_ratio <= max_height:
            self.ids.imageMap.width = max_width
            self.ids.imageMap.height = max_width * aspect_ratio
        else:
            self.ids.imageMap.height = max_height
            self.ids.imageMap.width = max_height * (1.0 / aspect_ratio)

        self.update_labels()

    def update_labels(self, *args):
        for label in self.col_labels:
            label.font_size = self.ids.imageMap.width / self.cols / 1.5

        for label in self.row_labels:
            label.font_size = self.ids.imageMap.height / self.rows / 1.5
