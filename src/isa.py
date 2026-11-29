"""Спецификация учебной виртуальной машины (УВМ), вариант 14.

Каждая команда занимает 5 байт. Поле A (биты 0—4) — код операции,
остальные поля располагаются по битам так, как указано в спецификации.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

COMMAND_SIZE = 5
OPCODE_FIELD = ("A", 0, 5)


@dataclass(frozen=True)
class CommandSpec:
    """Описание одной команды УВМ.

    Attributes:
        name: короткое имя команды.
        title: название по-русски.
        opcode: значение поля A.
        fields: поля кроме A — кортежи (имя, начальный бит, ширина).
    """

    name: str
    title: str
    opcode: int
    fields: Tuple[Tuple[str, int, int], ...]

    def layout(self):
        """Все поля команды, включая A: (имя, начальный бит, ширина)."""
        return (OPCODE_FIELD,) + self.fields

    def width(self, field):
        """Ширина поля в битах."""
        for name, _start, width in self.layout():
            if name == field:
                return width
        raise KeyError(field)


LOAD_CONST = CommandSpec(
    "load_const", "загрузка константы", 1,
    (("B", 5, 7), ("C", 12, 19)),
)
READ_MEM = CommandSpec(
    "read_mem", "чтение значения из памяти", 3,
    (("B", 5, 7), ("C", 12, 7), ("D", 19, 7)),
)
WRITE_MEM = CommandSpec(
    "write_mem", "запись значения в память", 20,
    (("B", 5, 7), ("C", 12, 7)),
)
NOT_EQUAL = CommandSpec(
    "not_equal", "бинарная операция \"!=\"", 21,
    (("B", 5, 7), ("C", 12, 7), ("D", 19, 17)),
)

COMMANDS: Dict[str, CommandSpec] = {
    spec.name: spec for spec in (LOAD_CONST, READ_MEM, WRITE_MEM, NOT_EQUAL)
}


def max_value(width):
    """Наибольшее значение, которое помещается в поле ширины width."""
    return (1 << width) - 1
