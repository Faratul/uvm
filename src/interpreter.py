"""Интерпретатор УВМ: выполняет двоичную программу и сохраняет дамп памяти.

Запуск: python src/interpreter.py программа.bin дамп.xml начало конец
Диапазон адресов дампа задаётся включительно.
"""

import argparse
import sys
from xml.etree.ElementTree import Element, ElementTree, SubElement, indent

from isa import (BSWAP, COMMAND_SIZE, FIELD_A, FIELD_B, LOAD_CONST,
                 READ_MEM, WRITE_MEM, UvmError, decode)

MEMORY_SIZE = 65536
WORD_SIZE = 4


def check_address(address):
    """Проверяет, что адрес лежит внутри памяти данных."""
    if address not in range(MEMORY_SIZE):
        raise UvmError(f"Адрес {address} вне памяти данных")


def byte_swap(value):
    """Меняет порядок байтов в 32-битном слове (bswap)."""
    raw = value.to_bytes(WORD_SIZE, "little")
    return int.from_bytes(raw, "big")


class Machine:
    """УВМ с раздельной памятью команд и памятью данных."""

    def __init__(self, code):
        """Создаёт машину. code - список команд по 5 байт."""
        self.code = code
        self.memory = [0] * MEMORY_SIZE
        self.acc = 0
        self.pc = 0
        self.handlers = {
            LOAD_CONST: self.load_const,
            READ_MEM: self.read_mem,
            WRITE_MEM: self.write_mem,
            BSWAP: self.bswap,
        }

    def load_const(self, operand):
        """Загрузка константы: acc = operand."""
        self.acc = operand

    def read_mem(self, operand):
        """Чтение из памяти: acc = memory[acc + operand]."""
        address = self.acc + operand
        check_address(address)
        self.acc = self.memory[address]

    def write_mem(self, operand):
        """Запись в память: memory[operand] = acc."""
        check_address(operand)
        self.memory[operand] = self.acc

    def bswap(self, operand):
        """Унарная операция: acc = bswap(memory[acc + operand])."""
        address = self.acc + operand
        check_address(address)
        self.acc = byte_swap(self.memory[address])

    def step(self):
        """Выполняет одну команду: чтение, декодирование, исполнение."""
        command = decode(self.code[self.pc])
        opcode = command[FIELD_A]
        if opcode not in self.handlers:
            raise UvmError(f"Команда {opcode} не реализована")
        self.handlers[opcode](command[FIELD_B])
        self.pc += 1

    def run(self):
        """Выполняет программу до конца памяти команд."""
        while self.pc < len(self.code):
            self.step()


def split_commands(data):
    """Делит двоичную программу на команды по 5 байт."""
    if len(data) % COMMAND_SIZE:
        raise UvmError("Размер файла не кратен размеру команды")
    return [data[start:start + COMMAND_SIZE]
            for start in range(0, len(data), COMMAND_SIZE)]


def check_range(first, last):
    """Проверяет диапазон адресов для дампа."""
    check_address(first)
    check_address(last)
    if first > last:
        raise UvmError("Начало диапазона больше его конца")


def build_dump(memory, first, last):
    """Строит XML-дерево с ячейками памяти от first до last."""
    root = Element("memory", first=str(first), last=str(last))
    for address in range(first, last + 1):
        SubElement(root, "cell", address=str(address),
                   value=str(memory[address]))
    return root


def save_dump(root, path):
    """Сохраняет XML-дерево в файл."""
    indent(root)
    ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def parse_args(argv):
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("program", help="путь к двоичной программе")
    parser.add_argument("dump", help="путь к XML-файлу дампа памяти")
    parser.add_argument("first", type=int, help="первый адрес дампа")
    parser.add_argument("last", type=int, help="последний адрес дампа")
    return parser.parse_args(argv)


def run(args):
    """Выполняет программу и сохраняет дамп памяти."""
    check_range(args.first, args.last)
    with open(args.program, "rb") as file:
        machine = Machine(split_commands(file.read()))
    machine.run()
    save_dump(build_dump(machine.memory, args.first, args.last), args.dump)


def main(argv=None):
    """Точка входа интерпретатора. Возвращает код завершения."""
    args = parse_args(argv)
    try:
        run(args)
    except (OSError, UvmError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
