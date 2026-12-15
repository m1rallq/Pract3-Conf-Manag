"""Командная строка интерпретатора и экспорт памяти в CSV."""

import argparse
import csv
import sys
from pathlib import Path

from interpreter import VMError, run_program

EXIT_ERROR = 1


def build_arg_parser():
    """Описывает входной файл, файл дампа и границы дампа."""
    parser = argparse.ArgumentParser(
        prog="uvm-interpret",
        description="Интерпретатор учебной виртуальной машины (вариант 14)",
    )
    parser.add_argument(
        "-i", "--input", required=True, type=Path, metavar="ФАЙЛ",
        help="бинарный файл с программой",
    )
    parser.add_argument(
        "-o", "--output", required=True, type=Path, metavar="ФАЙЛ",
        help="выходной CSV-файл",
    )
    parser.add_argument(
        "-r", "--range", required=True, nargs=2, type=int,
        dest="address_range", metavar=("ОТ", "ДО"),
        help="начальный и конечный адреса включительно",
    )
    return parser


def write_dump(path, memory, first, last):
    """Сохраняет ячейки памяти от first до last включительно."""
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("address", "value"))
        writer.writerows(
            (address, memory.get(address, 0))
            for address in range(first, last + 1)
        )


def main(argv=None):
    """Загружает программу, выполняет её и записывает дамп памяти."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    first, last = args.address_range
    if first < 0 or first > last:
        parser.error("диапазон должен удовлетворять условию 0 <= ОТ <= ДО")
    try:
        if args.input.resolve() == args.output.resolve():
            raise VMError("входной файл и файл дампа должны различаться")
        memory = run_program(args.input.read_bytes())
        write_dump(args.output, memory, first, last)
    except (OSError, VMError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    print(f"Дамп памяти сохранён: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
