"""Тесты командной строки ассемблера (этап 1)."""

import contextlib
import io
import os
import unittest

from main import main

HERE = os.path.dirname(__file__)
EXAMPLES = os.path.join(HERE, "..", "examples")
SPEC = os.path.join(EXAMPLES, "spec_tests.asm")
SPEC_OUTPUT = [
    "load_const: A=1, B=37, C=920",
    "read_mem: A=3, B=95, C=13, D=44",
    "write_mem: A=20, B=61, C=70",
    "not_equal: A=21, B=80, C=45, D=855",
]


def run_main(argv):
    """Запускает main и возвращает (код, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTest(unittest.TestCase):
    """Режим тестирования, подсчёт команд, ошибки."""

    def test_test_mode_matches_spec(self):
        """Вывод -t совпадает с полями из спецификации."""
        code, out, _err = run_main(["-i", SPEC, "-o", "x.bin", "-t"])
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[:len(SPEC_OUTPUT)], SPEC_OUTPUT)

    def test_count(self):
        """Печатается число разобранных команд."""
        _code, out, _err = run_main(["-i", SPEC, "-o", "x.bin"])
        self.assertEqual(out.strip(), "Разобрано команд: 4")

    def test_no_binary_on_stage1(self):
        """На этапе 1 двоичный файл не создаётся."""
        run_main(["-i", SPEC, "-o", "stage1_never.bin"])
        self.assertFalse(os.path.exists("stage1_never.bin"))

    def test_error_examples(self):
        """Файлы с ошибками: код 1, сообщение с номером строки."""
        folder = os.path.join(EXAMPLES, "errors")
        for name in sorted(os.listdir(folder)):
            with self.subTest(file=name):
                code, _out, err = run_main(
                    ["-i", os.path.join(folder, name), "-o", "x.bin"])
                self.assertEqual(code, 1)
                self.assertIn("строка", err)

    def test_missing_input(self):
        """Нет входного файла — ошибка."""
        code, _out, err = run_main(["-i", "no.asm", "-o", "x.bin"])
        self.assertEqual(code, 1)
        self.assertIn("ошибка", err)

    def test_missing_arguments(self):
        """Без -o — ошибка argparse."""
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["-i", SPEC])


if __name__ == "__main__":
    unittest.main()
