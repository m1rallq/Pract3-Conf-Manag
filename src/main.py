"""Ассемблер учебной виртуальной машины (УВМ), вариант 14.

Пример запуска::

    python src/main.py -i examples/spec_tests.asm -o program.bin -t
"""

import argparse
import sys

from assembler import AsmError, parse_program
from encoder import encode, encode_program, format_bytes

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
                        help="двоичный файл-результат")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования: вывести машинный код "
                             "каждой команды")
    return parser


def read_source(path):
    """Читает исходный файл в кодировке UTF-8."""
    with open(path, encoding="utf-8") as file:
        return file.read()


def write_binary(path, data):
    """Записывает машинный код в двоичный файл."""
    with open(path, "wb") as file:
        file.write(data)


def print_test_output(program):
    """Режим тестирования: байты каждой команды, как в спецификации."""
    for instruction in program:
        print(format_bytes(encode(instruction)))


def main(argv=None):
    """Ассемблирует программу и записывает двоичный файл."""
    args = build_arg_parser().parse_args(argv)
    try:
        program = parse_program(read_source(args.input))
        write_binary(args.output, encode_program(program))
    except AsmError as error:
        print(f"ошибка: {args.input}: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (OSError, UnicodeDecodeError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    if args.test:
        print_test_output(program)
    print(f"Ассемблировано команд: {len(program)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
