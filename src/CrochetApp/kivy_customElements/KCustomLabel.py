from kivy.uix.button import Label


class CustomLabel(Label):
    def __init__(self, text: str, **kwargs):
        super().__init__(
            text=text,
            size_hint=(None, None),
            halign="center",
            valign="middle",
            outline_color=(1, 1, 1),
            outline_width=1,
            color=(0, 0, 0),
        )

        self.text_size = self.size


class CrochetBaseLabel(Label):
    def __init__(self, num: int, **kwargs):
        super().__init__(**kwargs)
        self.text = str(num + 1)
        self.bind(size=self.setter("text_size"))


class CrochetRowLabel(CrochetBaseLabel):
    def __init__(self, num, **kwargs):
        super().__init__(num, **kwargs)
        self.valign = "middle"
        self.halign = "right"
        self.padding = (0, 0, 10, 0)


class CrochetColLabel(CrochetBaseLabel):
    def __init__(self, num, **kwargs):
        super().__init__(num, **kwargs)
        self.valign = "bottom"
        self.halign = "center"
