from enum import Enum

from PIL.Image import Image
from PIL.ImageEnhance import Brightness
from PIL.ImageFile import ImageFile


class BrightnessTypes(Enum):
    ACTIVE = 2
    INACTIVE = 0.5


def c_img_bright(img: ImageFile, bT: BrightnessTypes) -> Image:
    enhancer: Brightness = Brightness(img)
    enchanced_image: Image = enhancer.enhance(bT.value)
    return enchanced_image
