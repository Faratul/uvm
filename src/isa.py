"""Система команд учебной виртуальной машины (УВМ), вариант 16.

Каждая команда занимает 5 байт. Биты 0-7 - поле A (код операции),
дальше идёт поле B (операнд). Байты записываются от младшего к старшему.
"""

from collections import namedtuple

COMMAND_SIZE = 5
BYTE_ORDER = "little"
OPCODE_BITS = 8
OPCODE_MASK = 0xFF

FIELD_A = "A"
FIELD_B = "B"

LOAD_CONST = 23
READ_MEM = 105
WRITE_MEM = 216
BSWAP = 65

Command = namedtuple("Command", ["opcode", "operand", "width"])

COMMANDS = {
    "load_const": Command(LOAD_CONST, "value", 20),
    "read": Command(READ_MEM, "offset", 11),
    "write": Command(WRITE_MEM, "address", 27),
    "bswap": Command(BSWAP, "offset", 11),
}


class UvmError(Exception):
    """Ошибка ассемблера или интерпретатора УВМ."""


def check_operand(name, command, value):
    """Проверяет, что операнд - целое число, влезающее в поле B."""
    if type(value) is not int:
        raise UvmError(
            f"Команда {name}: поле {command.operand} должно быть целым")
    if value not in range(1 << command.width):
        largest = (1 << command.width) - 1
        raise UvmError(
            f"Команда {name}: поле {command.operand} вне диапазона "
            f"0..{largest}")


def to_ir(instruction):
    """Переводит команду из JSON в промежуточное представление.

    Результат - словарь вида {"A": код операции, "B": операнд}.
    """
    if not isinstance(instruction, dict):
        raise UvmError("Команда должна быть JSON-объектом")
    name = instruction.get("op")
    if not isinstance(name, str) or name not in COMMANDS:
        raise UvmError(f"Неизвестная команда: {name!r}")
    command = COMMANDS[name]
    value = instruction.get(command.operand)
    check_operand(name, command, value)
    return {FIELD_A: command.opcode, FIELD_B: value}


def encode(command):
    """Переводит команду из промежуточного представления в 5 байт."""
    number = command[FIELD_A] | (command[FIELD_B] << OPCODE_BITS)
    return number.to_bytes(COMMAND_SIZE, BYTE_ORDER)
