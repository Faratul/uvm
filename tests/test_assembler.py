"""Тесты ассемблера на примерах из спецификации УВМ."""

import unittest

from assembler import assemble
from isa import UvmError

SPEC_PROGRAM = [
    {"op": "load_const", "value": 414},
    {"op": "read", "offset": 741},
    {"op": "write", "address": 196},
    {"op": "bswap", "offset": 783},
]

SPEC_FIELDS = [
    {"A": 23, "B": 414},
    {"A": 105, "B": 741},
    {"A": 216, "B": 196},
    {"A": 65, "B": 783},
]


class AssemblerFieldsTest(unittest.TestCase):
    """Проверка промежуточного представления команд."""

    def test_spec_fields(self):
        """Поля команд совпадают с тестами из спецификации."""
        self.assertEqual(assemble(SPEC_PROGRAM), SPEC_FIELDS)

    def test_unknown_command(self):
        """Неизвестная команда вызывает ошибку."""
        with self.assertRaises(UvmError):
            assemble([{"op": "jump", "address": 1}])

    def test_missing_operand(self):
        """Команда без операнда вызывает ошибку."""
        with self.assertRaises(UvmError):
            assemble([{"op": "read"}])

    def test_operand_too_large(self):
        """Операнд, не влезающий в поле B, вызывает ошибку."""
        with self.assertRaises(UvmError):
            assemble([{"op": "load_const", "value": 1 << 20}])
        with self.assertRaises(UvmError):
            assemble([{"op": "bswap", "offset": 2048}])

    def test_negative_operand(self):
        """Отрицательный операнд вызывает ошибку."""
        with self.assertRaises(UvmError):
            assemble([{"op": "write", "address": -1}])


if __name__ == "__main__":
    unittest.main()
