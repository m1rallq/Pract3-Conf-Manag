"""Проверки интерфейса ассемблера и формата бинарного файла."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from main import main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
SPEC = EXAMPLES / "spec_tests.asm"
SPEC_OUTPUT = [
    "0xA1, 0x84, 0x39, 0x00, 0x00",
    "0xE3, 0xDB, 0x60, 0x01, 0x00",
    "0xB4, 0x67, 0x04, 0x00, 0x00",
    "0x15, 0xDA, 0xBA, 0x1A, 0x00",
]
SPEC_BINARY = bytes.fromhex("A184390000 E3DB600100 B467040000 15DABA1A00")


class CliTest(unittest.TestCase):
    """Проверки тестового режима, счётчика команд и ошибок."""

    def setUp(self):
        """Выделяет отдельную папку для результата каждого теста."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.output = Path(directory.name) / "program.bin"

    def run_main(self, source, *options):
        """Запускает ассемблер и возвращает код, stdout и stderr."""
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout):
            with contextlib.redirect_stderr(stderr):
                code = main([
                    "-i", str(source), "-o", str(self.output), *options,
                ])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_test_mode_matches_spec(self):
        """Проверяет четыре контрольные строки байтов."""
        code, stdout, _stderr = self.run_main(SPEC, "-t")
        self.assertEqual(code, 0)
        self.assertEqual(stdout.splitlines()[:-1], SPEC_OUTPUT)

    def test_count(self):
        """Проверяет число команд, напечатанное при обычном запуске."""
        code, stdout, _stderr = self.run_main(SPEC)
        self.assertEqual(code, 0)
        self.assertEqual(stdout.strip(), "Ассемблировано команд: 4")

    def test_binary_matches_spec(self):
        """Сравнивает все байты файла со спецификацией."""
        code, _stdout, _stderr = self.run_main(SPEC)
        self.assertEqual(code, 0)
        self.assertEqual(self.output.read_bytes(), SPEC_BINARY)

    def test_error_examples(self):
        """Проверяет ошибки исходника и отсутствие выходного файла."""
        for source in sorted((EXAMPLES / "errors").glob("*.asm")):
            with self.subTest(file=source.name):
                code, _stdout, stderr = self.run_main(source)
                self.assertEqual(code, 1)
                self.assertIn("строка", stderr)
                self.assertFalse(self.output.exists())

    def test_missing_input(self):
        """Проверяет диагностику отсутствующего исходника."""
        code, _stdout, stderr = self.run_main(EXAMPLES / "missing.asm")
        self.assertEqual(code, 1)
        self.assertIn("ошибка", stderr)

    def test_missing_arguments(self):
        """Проверяет обязательность аргумента -o."""
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as context:
                main(["-i", str(SPEC)])
        self.assertEqual(context.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
