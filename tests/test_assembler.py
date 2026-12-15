"""Тесты разбора языка ассемблера в промежуточное представление."""

import unittest

from assembler import AsmError, parse_program

SPEC_FIELDS = [
    ("r37 = 920", "load_const", {"A": 1, "B": 37, "C": 920}),
    ("r44 = mem[r13 + 95]", "read_mem",
     {"A": 3, "B": 95, "C": 13, "D": 44}),
    ("mem[r70] = r61", "write_mem", {"A": 20, "B": 61, "C": 70}),
    ("r45 = mem[855] != r80", "not_equal",
     {"A": 21, "B": 80, "C": 45, "D": 855}),
]


def single(text):
    """Разбирает одну команду."""
    return parse_program(text)[0]


class SpecFieldsTest(unittest.TestCase):
    """Поля совпадают с тестами из спецификации УВМ."""

    def test_spec_commands(self):
        """Все четыре команды дают поля из спецификации."""
        for text, name, fields in SPEC_FIELDS:
            with self.subTest(command=text):
                instruction = single(text)
                self.assertEqual(instruction.name, name)
                self.assertEqual(instruction.fields, fields)

    def test_format_like_spec(self):
        """Формат вывода полей как в спецификации."""
        self.assertEqual(single("r37 = 920").format_fields(),
                         "A=1, B=37, C=920")


class SyntaxTest(unittest.TestCase):
    """Варианты записи команд."""

    def test_hex_numbers(self):
        """Шестнадцатеричные числа."""
        self.assertEqual(single("r1 = 0x398").fields["C"], 920)

    def test_spaces_optional(self):
        """Пробелы вокруг знаков необязательны."""
        self.assertEqual(single("r44=mem[r13+95]").fields,
                         single("r44 = mem[ r13 + 95 ]").fields)

    def test_offset_optional(self):
        """mem[rN] без смещения — смещение 0."""
        self.assertEqual(single("r1 = mem[r2]").fields["B"], 0)

    def test_comments_and_blank_lines(self):
        """Комментарии и пустые строки пропускаются, номера строк верны."""
        program = parse_program("# заголовок\n\nr1 = 1  # c\nr2 = 2\n")
        self.assertEqual([item.line for item in program], [3, 4])

    def test_source_kept(self):
        """Исходный текст команды сохраняется без комментария."""
        self.assertEqual(single("r1 = 1   # x").source, "r1 = 1")

    def test_max_values(self):
        """Граничные значения полей допустимы."""
        instruction = single("r127 = mem[131071] != r127")
        self.assertEqual(instruction.fields["D"], 131071)
        self.assertEqual(single("r0 = 524287").fields["C"], 524287)

    def test_empty_program(self):
        """Пустая программа — пустой список."""
        self.assertEqual(parse_program("\n# только комментарий\n"), [])


class ErrorTest(unittest.TestCase):
    """Ошибки в программе."""

    def check(self, text, fragment):
        """Проверяет ошибку с нужным текстом."""
        with self.assertRaisesRegex(AsmError, fragment):
            parse_program(text)

    def test_unknown_command(self):
        """Непонятная строка."""
        self.check("r1 + 5", "не удалось разобрать")

    def test_negative(self):
        """Отрицательные числа не поддерживаются."""
        self.check("r1 = -5", "не удалось разобрать")

    def test_register_too_big(self):
        """Адрес регистра больше 127."""
        self.check("r128 = 1", "0..127")

    def test_constant_too_big(self):
        """Константа больше 19 бит."""
        self.check("r1 = 524288", "0..524287")

    def test_offset_too_big(self):
        """Смещение больше 127."""
        self.check("r1 = mem[r2 + 128]", "смещение")

    def test_address_too_big(self):
        """Адрес памяти в операции != больше 17 бит."""
        self.check("r1 = mem[131072] != r2", "0..131071")

    def test_write_to_constant_address(self):
        """mem[число] = rN не поддерживается: адрес только в регистре."""
        self.check("mem[5] = r1", "не удалось разобрать")

    def test_line_number(self):
        """В ошибке указан номер строки."""
        with self.assertRaises(AsmError) as context:
            parse_program("r1 = 1\n\nbad\n")
        self.assertEqual(context.exception.line, 3)


if __name__ == "__main__":
    unittest.main()
