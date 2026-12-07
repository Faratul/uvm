"""Тесты АЛУ: команда bswap."""

import unittest

from interpreter import byte_swap
from tests.helpers import run_example, run_program

NUMBER = 0x000AC0DE
SWAPPED = 0xDEC00A00
ONE_SWAPPED = 0x01000000


class ByteSwapTest(unittest.TestCase):
    """Проверка перестановки байтов."""

    def test_byte_swap_function(self):
        """Функция меняет порядок четырёх байт."""
        self.assertEqual(byte_swap(NUMBER), SWAPPED)
        self.assertEqual(byte_swap(1), ONE_SWAPPED)
        self.assertEqual(byte_swap(0), 0)

    def test_bswap_command(self):
        """Команда читает memory[acc + offset] и кладёт результат в acc."""
        machine = run_program([
            {"op": "load_const", "value": NUMBER},
            {"op": "write", "address": 7},
            {"op": "load_const", "value": 5},
            {"op": "bswap", "offset": 2},
        ])
        self.assertEqual(machine.acc, SWAPPED)
        self.assertEqual(machine.memory[7], NUMBER)

    def test_demo_program(self):
        """Демонстрационная программа сохраняет результаты в память."""
        memory = run_example("bswap_demo.json").memory
        self.assertEqual(memory[0], NUMBER)
        self.assertEqual(memory[1], SWAPPED)
        self.assertEqual(memory[2], NUMBER)
        self.assertEqual(memory[3], 1)
        self.assertEqual(memory[4], ONE_SWAPPED)


if __name__ == "__main__":
    unittest.main()
