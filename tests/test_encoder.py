"""Тесты машинного кода: байты как в спецификации УВМ."""

import os
import unittest

from assembler import parse_program
from encoder import encode, encode_program, format_bytes

HERE = os.path.dirname(__file__)
SPEC_BYTES = [
    ("r37 = 920", "0xA1, 0x84, 0x39, 0x00, 0x00"),
    ("r44 = mem[r13 + 95]", "0xE3, 0xDB, 0x60, 0x01, 0x00"),
    ("mem[r70] = r61", "0xB4, 0x67, 0x04, 0x00, 0x00"),
    ("r45 = mem[855] != r80", "0x15, 0xDA, 0xBA, 0x1A, 0x00"),
]


class EncodeTest(unittest.TestCase):
    """Кодирование отдельных команд."""

    def test_spec_bytes(self):
        """Каждая команда даёт байты из спецификации."""
        for text, expected in SPEC_BYTES:
            with self.subTest(command=text):
                data = encode(parse_program(text)[0])
                self.assertEqual(format_bytes(data), expected)

    def test_size(self):
        """Каждая команда — ровно 5 байт."""
        self.assertEqual(len(encode(parse_program("r0 = 0")[0])), 5)

    def test_max_fields_fit(self):
        """Максимальные значения полей помещаются в 5 байт."""
        data = encode(parse_program("r127 = mem[131071] != r127")[0])
        self.assertEqual(format_bytes(data), "0xF5, 0xFF, 0xFF, 0xFF, 0x0F")

    def test_opcode_in_low_bits(self):
        """Код операции — в младших 5 битах первого байта."""
        data = encode(parse_program("mem[r0] = r0")[0])
        self.assertEqual(data[0] & 0x1F, 20)


class ProgramTest(unittest.TestCase):
    """Кодирование программы целиком."""

    def test_spec_file(self):
        """Файл spec_tests.asm даёт все четыре последовательности подряд."""
        path = os.path.join(HERE, "..", "examples", "spec_tests.asm")
        with open(path, encoding="utf-8") as file:
            data = encode_program(parse_program(file.read()))
        expected = bytes.fromhex("A184390000 E3DB600100 B467040000 "
                                 "15DABA1A00")
        self.assertEqual(data, expected)

    def test_empty(self):
        """Пустая программа — пустой файл."""
        self.assertEqual(encode_program([]), b"")


if __name__ == "__main__":
    unittest.main()
