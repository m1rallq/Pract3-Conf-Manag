<<<<<<< Updated upstream
"""Ассемблер учебной виртуальной машины (УВМ), вариант 14.

Пример запуска::

    python src/main.py -i examples/spec_tests.asm -o program.bin -t
"""
=======
"""Командная строка ассемблера УВМ и переход к интерпретатору."""
>>>>>>> Stashed changes

import argparse
import sys
from pathlib import Path

from assembler import AsmError, parse_program
<<<<<<< Updated upstream
from encoder import encode, encode_program, format_bytes
=======
from encoder import encode_program, format_bytes
from interpreter_cli import main as interpret
from isa import COMMAND_SIZE
>>>>>>> Stashed changes

EXIT_ERROR = 1


def build_arg_parser():
    """Описывает входной файл, двоичный выход и тестовый режим."""
    parser = argparse.ArgumentParser(
        prog="uvm-asm",
        description="Ассемблер учебной виртуальной машины (вариант 14)",
        epilog="Для запуска интерпретатора передайте interpret --help.",
    )
    parser.add_argument(
        "-i", "--input", required=True, type=Path, metavar="ФАЙЛ",
        help="исходный файл с текстом программы",
    )
    parser.add_argument(
        "-o", "--output", required=True, type=Path, metavar="ФАЙЛ",
        help="двоичный файл-результат",
    )
    parser.add_argument(
        "-t", "--test", action="store_true",
        help="вывести байты каждой команды",
    )
<<<<<<< Updated upstream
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
=======
    return parser


def print_test_output(data):
    """Выводит байты машинного кода по одной команде на строку."""
    for start in range(0, len(data), COMMAND_SIZE):
        print(format_bytes(data[start:start + COMMAND_SIZE]))


def main(argv=None):
    """Собирает программу или запускает подкоманду interpret."""
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "interpret":
        return interpret(argv[1:])
    args = build_arg_parser().parse_args(argv)
    try:
        program = parse_program(args.input.read_text(encoding="utf-8"))
        data = encode_program(program)
        args.output.write_bytes(data)
>>>>>>> Stashed changes
    except AsmError as error:
        print(f"ошибка: {args.input}: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (OSError, UnicodeDecodeError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    if args.test:
<<<<<<< Updated upstream
        print_test_output(program)
=======
        print_test_output(data)
>>>>>>> Stashed changes
    print(f"Ассемблировано команд: {len(program)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
