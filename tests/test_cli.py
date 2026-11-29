"""Тесты командной строки ассемблера."""

import contextlib
import io
import os
import tempfile
import unittest

from main import main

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
        self.assertEqual(code, 1)
        self.assertIn("ошибка", err)

    def test_missing_arguments(self):
        """Без -i и -o — ошибка argparse."""
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["-i", SPEC])


if __name__ == "__main__":
    unittest.main()
