"""Ассемблер УВМ: переводит программу из JSON во внутреннее представление.

Запуск: python src/assembler.py программа.json результат.bin [--test]
"""

import argparse
import json
import sys

from isa import FIELD_A, FIELD_B, UvmError, to_ir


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


def format_fields(command):
    """Форматирует поля команды как в спецификации: A=23, B=414."""
    return f"A={command[FIELD_A]}, B={command[FIELD_B]}"


def parse_args(argv):
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ")
    parser.add_argument("source", help="путь к исходному файлу (JSON)")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "--test", action="store_true", help="режим тестирования")
    return parser.parse_args(argv)


def run(args):
    """Ассемблирует программу и выводит результат в режиме тестирования."""
    commands = assemble(load_program(args.source))
    if args.test:
        for command in commands:
            print(format_fields(command))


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
