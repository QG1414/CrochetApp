from pathlib import Path

from kivy.uix.image import Image


class CrochetCustomImage(Image):
    def __init__(self, source: Path | None, **kwargs):
        super().__init__(**kwargs)

        if source is not None:
            self.source = str(source)
            self.size_hint = (1, 1)
            self.allow_stretch = True
            self.keep_ratio = False
