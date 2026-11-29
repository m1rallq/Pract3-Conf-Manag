"""Перевод промежуточного представления в машинный код УВМ.

Значения полей сдвигаются на свои начальные биты и объединяются
в одно число, которое записывается в 5 байт, младший байт первым
(little-endian) — так, как в тестах спецификации.
"""

from isa import COMMAND_SIZE, COMMANDS

BYTE_ORDER = "little"


def encode(instruction):
    """Кодирует одну команду в 5 байт."""
    spec = COMMANDS[instruction.name]
    word = 0
    for name, start, _width in spec.layout():
        word |= instruction.fields[name] << start
    return word.to_bytes(COMMAND_SIZE, BYTE_ORDER)


def encode_program(program):
    """Кодирует список команд в одну последовательность байтов."""
    return b"".join(encode(instruction) for instruction in program)


def format_bytes(data):
    """Байты в формате спецификации: 0xA1, 0x84, 0x39, 0x00, 0x00."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
