"""Проверки декодирования, общей памяти и сквозного запуска."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

from assembler import parse_program
from encoder import encode_program
from interpreter import VMError, decode, run_program
from main import main
from tests.test_assembler import SPEC_FIELDS
from tests.test_cli import SPEC_OUTPUT

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class InterpreterTest(unittest.TestCase):
    """Проверяет требования этапа 3."""

    def test_decodes_spec_bytes(self):
        """Декодирует эталонные байты всех команд в исходные поля."""
        for byte_line, (_text, name, fields) in zip(SPEC_OUTPUT, SPEC_FIELDS):
            with self.subTest(command=name):
                octets = (int(byte, 16) for byte in byte_line.split(", "))
                instruction = decode(int.from_bytes(bytes(octets), "little"))
                self.assertEqual(instruction.name, name)
                self.assertEqual(instruction.fields, fields)

    def test_code_and_data_share_memory(self):
        """Изменение будущей команды влияет на её выполнение."""
        program = parse_program(
            "r1 = mem[r0 + 6]\n"
            "r2 = 4\n"
            "mem[r2] = r1\n"
            "r3 = 100\n"
            "r4 = 1\n"
            "mem[r3] = r4\n"
            "r4 = 2\n"
        )
        memory = run_program(encode_program(program))
        self.assertEqual(memory[4], memory[6])
        self.assertEqual(memory[100], 2)

    def test_partial_instruction(self):
        """Бинарный файл с неполной командой вызывает ошибку."""
        with self.assertRaisesRegex(VMError, "кратен 5"):
            run_program(b"\x01")

    def test_unknown_opcode(self):
        """Ошибка неизвестной операции содержит её адрес в памяти."""
        with self.assertRaisesRegex(VMError, "адрес команды 0"):
            run_program(bytes(5))

    def test_copy_array_csv(self):
        """Прогоняет копирование через оба CLI и проверяет строки CSV."""
        source = EXAMPLES / "copy_array.asm"
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "copy_array.bin"
            dump = Path(directory) / "copy_array.csv"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    main(["-i", str(source), "-o", str(binary)]), 0,
                )
                code = main([
                    "interpret", "-i", str(binary), "-o", str(dump),
                    "-r", "100", "202",
                ])
                self.assertEqual(code, 0)
            with dump.open(encoding="utf-8", newline="") as file:
                rows = list(csv.reader(file))
        self.assertEqual(rows[0], ["address", "value"])
        self.assertEqual([int(row[0]) for row in rows[1:]],
                         list(range(100, 203)))
        values = {int(address): int(value) for address, value in rows[1:]}
        self.assertEqual([values[index] for index in range(100, 103)],
                         [7, 42, 105])
        self.assertEqual([values[index] for index in range(200, 203)],
                         [7, 42, 105])
        self.assertEqual(values[103], 0)


if __name__ == "__main__":
    unittest.main()
