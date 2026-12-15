<<<<<<< Updated upstream
"""Тесты командной строки ассемблера."""

import contextlib
import io
import os
=======
"""Проверки интерфейса ассемблера и формата бинарного файла."""

import contextlib
import io
>>>>>>> Stashed changes
import tempfile
import unittest
from pathlib import Path

from main import main

<<<<<<< Updated upstream
HERE = os.path.dirname(__file__)
EXAMPLES = os.path.join(HERE, "..", "examples")
SPEC = os.path.join(EXAMPLES, "spec_tests.asm")


def run_main(argv):
    """Запускает main и возвращает (код, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTest(unittest.TestCase):
    """Работа с файлами, режим тестирования, ошибки."""

    def temp_path(self, suffix):
        """Путь к временному файлу, удаляемому после теста."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return os.path.join(folder.name, f"file{suffix}")

    def test_writes_binary_and_count(self):
        """Записывается двоичный файл, печатается число команд."""
        output = self.temp_path(".bin")
        code, out, _err = run_main(["-i", SPEC, "-o", output])
        self.assertEqual(code, 0)
        self.assertIn("Ассемблировано команд: 4", out)
        with open(output, "rb") as file:
            self.assertEqual(len(file.read()), 20)

    def test_test_mode_prints_bytes(self):
        """В режиме тестирования печатаются байты каждой команды."""
        output = self.temp_path(".bin")
        _code, out, _err = run_main(["-i", SPEC, "-o", output, "-t"])
        self.assertIn("0xA1, 0x84, 0x39, 0x00, 0x00", out)
        self.assertIn("0x15, 0xDA, 0xBA, 0x1A, 0x00", out)

    def test_no_bytes_without_test_mode(self):
        """Без -t байты не печатаются."""
        output = self.temp_path(".bin")
        _code, out, _err = run_main(["-i", SPEC, "-o", output])
        self.assertNotIn("0xA1", out)

    def test_error_examples(self):
        """Файлы с ошибками: код 1, сообщение с номером строки."""
        folder = os.path.join(EXAMPLES, "errors")
        for name in sorted(os.listdir(folder)):
            with self.subTest(file=name):
                output = self.temp_path(".bin")
                code, _out, err = run_main(
                    ["-i", os.path.join(folder, name), "-o", output])
                self.assertEqual(code, 1)
                self.assertIn("строка", err)
                self.assertFalse(os.path.exists(output))

    def test_missing_input(self):
        """Нет входного файла — ошибка."""
        code, _out, err = run_main(["-i", "no.asm", "-o",
                                    self.temp_path(".bin")])
=======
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
>>>>>>> Stashed changes
        self.assertEqual(code, 1)
        self.assertIn("ошибка", stderr)

    def test_missing_arguments(self):
<<<<<<< Updated upstream
        """Без -i и -o — ошибка argparse."""
=======
        """Проверяет обязательность аргумента -o."""
>>>>>>> Stashed changes
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as context:
                main(["-i", str(SPEC)])
        self.assertEqual(context.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
