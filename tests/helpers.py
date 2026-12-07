"""Общие функции для тестов."""

import os

from assembler import assemble, load_program, to_machine_code
from interpreter import Machine, split_commands

ROOT_DIR = os.path.join(os.path.dirname(__file__), "..")


def example_path(name):
    """Возвращает путь к программе из папки examples."""
    return os.path.join(ROOT_DIR, "examples", name)


def run_program(program):
    """Ассемблирует список команд, выполняет его и возвращает машину."""
    code = to_machine_code(assemble(program))
    machine = Machine(split_commands(code))
    machine.run()
    return machine


def run_example(name):
    """Выполняет программу из папки examples и возвращает машину."""
    return run_program(load_program(example_path(name)))
