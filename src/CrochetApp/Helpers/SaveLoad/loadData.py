from enum import Enum


class DataNames(Enum):
    ROWS = "rows"
    COLS = "cols"
    CURR_ROW = "currentRow"
    DIRECT = "directory"
    COUNTER = "counter"


class CrochetLoadData:

    fields: list[str] = ["rows", "cols", "curr_row", "direct", "counter"]

    # region INIT

    def __init__(self) -> None:
        self.__rows: int = 0
        self.__cols: int = 0
        self.__curr_row: int = 1
        self.__direct: int = -1
        self.__counter: int = 1

    def __str__(self) -> str:
        return f"""{self.rows}
{self.cols}
{self.curr_row}
{self.direct}
{self.counter}
"""

    def load_data_to_class(self, data: list[str]) -> None:
        for name, value in zip(self.fields, data):
            setattr(self, name, int(value))

    # endregion INIT

    # region GETTERS_SETTERS

    @property
    def rows(self) -> int:
        return self.__rows

    @rows.setter
    def rows(self, value: int) -> None:
        self.__rows = value

    @property
    def cols(self) -> int:
        return self.__cols

    @cols.setter
    def cols(self, value: int) -> None:
        self.__cols = value

    @property
    def curr_row(self) -> int:
        return self.__curr_row

    @curr_row.setter
    def curr_row(self, value: int) -> None:
        self.__curr_row = value

    @property
    def direct(self) -> int:
        return self.__direct

    @direct.setter
    def direct(self, value: int) -> None:
        self.__direct = value

    @property
    def counter(self) -> int:
        return self.__counter

    @counter.setter
    def counter(self, value) -> None:
        self.__counter = value

    # endregion GETTERS_SETTERS
