"""Командная строка ассемблера УВМ и переход к интерпретатору."""

import argparse
import sys
from pathlib import Path

from assembler import AsmError, parse_program
from encoder import encode_program, format_bytes
from interpreter_cli import main as interpret
from isa import COMMAND_SIZE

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
    except AsmError as error:
        print(f"ошибка: {args.input}: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (OSError, UnicodeDecodeError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    if args.test:
        print_test_output(data)
    print(f"Ассемблировано команд: {len(program)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
