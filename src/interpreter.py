"""Декодирование и выполнение базовых команд УВМ варианта 14."""

from assembler import Instruction
from encoder import BYTE_ORDER
from isa import (
    COMMAND_SIZE,
    COMMANDS,
    LOAD_CONST,
    OPCODE_FIELD,
    READ_MEM,
    WRITE_MEM,
    max_value,
)

REGISTER_COUNT = max_value(LOAD_CONST.width("B")) + 1
COMMANDS_BY_OPCODE = {spec.opcode: spec for spec in COMMANDS.values()}


class VMError(Exception):
    """Ошибка загрузки или исполнения программы УВМ."""


def extract_field(word, start, width):
    """Возвращает значение поля с указанным начальным битом и шириной."""
    return (word >> start) & max_value(width)


def decode(word):
    """Восстанавливает имя и поля команды из машинного слова."""
    _, start, width = OPCODE_FIELD
    opcode = extract_field(word, start, width)
    spec = COMMANDS_BY_OPCODE.get(opcode)
    if spec is None:
        raise VMError(f"неизвестный код операции {opcode}")
    fields = {
        name: extract_field(word, start, width)
        for name, start, width in spec.layout()
    }
    return Instruction(spec.name, fields)


def load_program(data):
    """Заполняет память командами из бинарного файла, начиная с адреса 0."""
    if len(data) % COMMAND_SIZE:
        raise VMError(
            f"размер бинарного файла должен быть кратен {COMMAND_SIZE}"
        )
    return {
        address: int.from_bytes(data[start:start + COMMAND_SIZE], BYTE_ORDER)
        for address, start in enumerate(range(0, len(data), COMMAND_SIZE))
    }


def load_const(fields, registers, _memory):
    """Записывает константу C в регистр B."""
    registers[fields["B"]] = fields["C"]


def read_mem(fields, registers, memory):
    """Записывает значение памяти по адресу reg[C] + B в регистр D."""
    address = registers[fields["C"]] + fields["B"]
    registers[fields["D"]] = memory.get(address, 0)


def write_mem(fields, registers, memory):
    """Записывает значение регистра B в память по адресу reg[C]."""
    address = registers[fields["C"]]
    memory[address] = registers[fields["B"]]


HANDLERS = {
    LOAD_CONST.name: load_const,
    READ_MEM.name: read_mem,
    WRITE_MEM.name: write_mem,
}


def execute(instruction, registers, memory):
    """Вызывает обработчик декодированной команды."""
    handler = HANDLERS.get(instruction.name)
    if handler is None:
        raise VMError(f"выполнение {instruction.name} не входит в этап 3")
    handler(instruction.fields, registers, memory)


def run_program(data):
    """Выполняет команды по порядку и возвращает общую память."""
    memory = load_program(data)
    registers = [0] * REGISTER_COUNT
    for address in range(len(memory)):
        try:
            instruction = decode(memory[address])
            execute(instruction, registers, memory)
        except VMError as error:
            raise VMError(f"адрес команды {address}: {error}") from error
    return memory
