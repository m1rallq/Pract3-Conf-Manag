"""Разбор текста на языке ассемблера в промежуточное представление.

Язык использует «алгебраический» синтаксис, по одной команде в строке:

    r37 = 920                  загрузка константы
    r44 = mem[r13 + 95]        чтение из памяти (смещение можно опустить)
    mem[r70] = r61             запись в память
    r45 = mem[855] != r80      бинарная операция "!="

r<N> — регистр с адресом N, mem[...] — ячейка памяти. Числа десятичные
или шестнадцатеричные (0x1F). Комментарий начинается с '#'.
"""

import re
from dataclasses import dataclass, field
from typing import Dict

from isa import COMMANDS, max_value

COMMENT = "#"
SYNTAX_HINT = ("допустимые формы: rN = число; rN = mem[rM + смещение]; "
               "mem[rN] = rM; rN = mem[адрес] != rM")
NUM = r"(0[xX][0-9a-fA-F]+|\d+)"
REG = r"r(\d+)"
PATTERNS = [
    ("not_equal",
     re.compile(rf"^{REG}\s*=\s*mem\[\s*{NUM}\s*\]\s*!=\s*{REG}$"),
     ("C", "D", "B")),
    ("read_mem",
     re.compile(rf"^{REG}\s*=\s*mem\[\s*{REG}\s*(?:\+\s*{NUM}\s*)?\]$"),
     ("D", "C", "B")),
    ("write_mem",
     re.compile(rf"^mem\[\s*{REG}\s*\]\s*=\s*{REG}$"),
     ("C", "B")),
    ("load_const",
     re.compile(rf"^{REG}\s*=\s*{NUM}$"),
     ("B", "C")),
]
FIELD_MEANING = {
    ("load_const", "B"): "адрес регистра-результата",
    ("load_const", "C"): "константа",
    ("read_mem", "B"): "смещение",
    ("read_mem", "C"): "адрес регистра с базовым адресом",
    ("read_mem", "D"): "адрес регистра-результата",
    ("write_mem", "B"): "адрес регистра со значением",
    ("write_mem", "C"): "адрес регистра с адресом ячейки",
    ("not_equal", "B"): "адрес регистра-операнда",
    ("not_equal", "C"): "адрес регистра-результата",
    ("not_equal", "D"): "адрес ячейки памяти",
}


class AsmError(Exception):
    """Ошибка в тексте программы на ассемблере."""

    def __init__(self, message, line):
        """Запоминает сообщение и номер строки."""
        super().__init__(message)
        self.message = message
        self.line = line

    def __str__(self):
        """Текст вида «строка 3: описание»."""
        return f"строка {self.line}: {self.message}"


@dataclass
class Instruction:
    """Команда в промежуточном представлении.

    Attributes:
        name: имя команды (load_const, read_mem, write_mem, not_equal).
        fields: значения полей, включая A: {"A": 1, "B": 37, "C": 920}.
        line: номер строки в исходном файле.
        source: исходный текст команды.
    """

    name: str
    fields: Dict[str, int] = field(default_factory=dict)
    line: int = 0
    source: str = ""

    def format_fields(self):
        """Поля в формате спецификации: A=1, B=37, C=920."""
        return ", ".join(f"{key}={value}"
                         for key, value in self.fields.items())


def parse_number(text):
    """Число в десятичной или шестнадцатеричной записи."""
    return int(text, 16) if text.lower().startswith("0x") else int(text)


def strip_comment(line):
    """Убирает комментарий и пробелы по краям."""
    return line.split(COMMENT, 1)[0].strip()


def check_range(name, field_name, value, line):
    """Проверяет, что значение помещается в поле команды."""
    limit = max_value(COMMANDS[name].width(field_name))
    if value > limit:
        meaning = FIELD_MEANING[(name, field_name)]
        raise AsmError(f"{meaning} {value} вне диапазона 0..{limit} "
                       f"(поле {field_name})", line)


def build(name, order, groups, line, source):
    """Создаёт Instruction из найденных групп регулярного выражения."""
    spec = COMMANDS[name]
    values = dict(zip(order, groups))
    fields = {"A": spec.opcode}
    for field_name, _start, _width in spec.fields:
        raw = values.get(field_name)
        value = parse_number(raw) if raw is not None else 0
        check_range(name, field_name, value, line)
        fields[field_name] = value
    return Instruction(name, fields, line, source)


def parse_line(text, line):
    """Разбирает одну строку без комментария в Instruction."""
    for name, pattern, order in PATTERNS:
        match = pattern.match(text)
        if match:
            return build(name, order, match.groups(), line, text)
    raise AsmError(f"не удалось разобрать команду '{text}' "
                   f"({SYNTAX_HINT})", line)


def parse_program(text):
    """Переводит текст программы в список Instruction.

    Пустые строки и комментарии пропускаются.

    Raises:
        AsmError: если строку не удалось разобрать или поле вне диапазона.
    """
    program = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = strip_comment(raw)
        if line:
            program.append(parse_line(line, number))
    return program
