"""Ассемблер УВМ: переводит программу из JSON во внутреннее представление.

Запуск: python src/assembler.py программа.json результат.bin [--test]
"""

import argparse
import json
import sys

from isa import COMMAND_SIZE, UvmError, encode, to_ir


def load_program(path):
    """Читает программу на языке ассемблера (JSON-список команд)."""
    with open(path, encoding="utf-8") as file:
        program = json.load(file)
    if not isinstance(program, list):
        raise UvmError("Программа должна быть JSON-списком команд")
    return program


def assemble(program):
    """Переводит список команд в список промежуточных представлений."""
    return [to_ir(instruction) for instruction in program]


def to_machine_code(commands):
    """Переводит промежуточное представление в машинный код."""
    return b"".join(encode(command) for command in commands)


def format_bytes(code):
    """Форматирует байты как в спецификации: 0x17, 0x9E, 0x01."""
    return ", ".join(f"0x{byte:02X}" for byte in code)


def parse_args(argv):
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ")
    parser.add_argument("source", help="путь к исходному файлу (JSON)")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "--test", action="store_true", help="режим тестирования")
    return parser.parse_args(argv)


def print_test(code):
    """Выводит машинный код: одна команда в строке."""
    for start in range(0, len(code), COMMAND_SIZE):
        print(format_bytes(code[start:start + COMMAND_SIZE]))


def run(args):
    """Ассемблирует программу, пишет двоичный файл и выводит его размер."""
    commands = assemble(load_program(args.source))
    code = to_machine_code(commands)
    with open(args.output, "wb") as file:
        file.write(code)
    print(f"Размер двоичного файла: {len(code)} байт")
    if args.test:
        print_test(code)


def main(argv=None):
    """Точка входа ассемблера. Возвращает код завершения."""
    args = parse_args(argv)
    try:
        run(args)
    except (OSError, ValueError, UvmError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
