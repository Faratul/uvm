"""Общие функции для тестов."""

import os

ROOT_DIR = os.path.join(os.path.dirname(__file__), "..")


def example_path(name):
    """Возвращает путь к программе из папки examples."""
    return os.path.join(ROOT_DIR, "examples", name)
