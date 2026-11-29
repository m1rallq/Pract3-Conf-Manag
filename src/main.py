"""Ассемблер учебной виртуальной машины (УВМ), вариант 14. Этап 1.

Этап 1 переводит текст программы в промежуточное представление
(список команд с полями A, B, C, D). Двоичный файл появится на этапе 2.

Пример запуска::

    python src/main.py -i examples/spec_tests.asm -o program.bin -t
"""

import argparse
import sys

from assembler import AsmError, parse_program

EXIT_ERROR = 1


def build_arg_parser():
    """Разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="uvm-asm",
        description="Ассемблер учебной виртуальной машины (вариант 14)",
    )
    parser.add_argument("-i", "--input", required=True, metavar="ФАЙЛ",
                        help="исходный файл с текстом программы")
    parser.add_argument("-o", "--output", required=True, metavar="ФАЙЛ",
                        help="двоичный файл-результат "
                             "(записывается начиная с этапа 2)")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования: вывести промежуточное "
                             "представление (поля и значения)")
    return parser


def read_source(path):
    """Читает исходный файл в кодировке UTF-8."""
    with open(path, encoding="utf-8") as file:
        return file.read()


def print_test_output(program):
    """Режим тестирования: поля каждой команды, как в спецификации."""
    for instruction in program:
        print(f"{instruction.name}: {instruction.format_fields()}")


def main(argv=None):
    """Переводит программу в промежуточное представление."""
    args = build_arg_parser().parse_args(argv)
    try:
        program = parse_program(read_source(args.input))
    except AsmError as error:
        print(f"ошибка: {args.input}: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (OSError, UnicodeDecodeError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    if args.test:
        print_test_output(program)
    print(f"Разобрано команд: {len(program)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
