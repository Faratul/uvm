"""Тесты ассемблера на примерах из спецификации УВМ."""

import contextlib
import io
import os
import tempfile
import unittest

from assembler import assemble, main, to_machine_code
from isa import UvmError
from tests.helpers import example_path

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

SPEC_BYTES = [
    bytes([0x17, 0x9E, 0x01, 0x00, 0x00]),
    bytes([0x69, 0xE5, 0x02, 0x00, 0x00]),
    bytes([0xD8, 0xC4, 0x00, 0x00, 0x00]),
    bytes([0x41, 0x0F, 0x03, 0x00, 0x00]),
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


class AssemblerBytesTest(unittest.TestCase):
    """Проверка машинного кода и консольного приложения."""

    def test_spec_bytes(self):
        """Байты команд совпадают с тестами из спецификации."""
        code = to_machine_code(assemble(SPEC_PROGRAM))
        self.assertEqual(code, b"".join(SPEC_BYTES))

    def test_cli_spec_example(self):
        """Программа spec_test.json даёт байты из спецификации."""
        source = example_path("spec_test.json")
        with tempfile.TemporaryDirectory() as folder:
            output = os.path.join(folder, "spec.bin")
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                status = main([source, output, "--test"])
            with open(output, "rb") as file:
                written = file.read()
        self.assertEqual(status, 0)
        self.assertEqual(written, b"".join(SPEC_BYTES))
        self.assertIn("Размер двоичного файла: 20 байт", stream.getvalue())
        self.assertIn("0x17, 0x9E, 0x01, 0x00, 0x00", stream.getvalue())

    def test_cli_error(self):
        """Несуществующий файл даёт код завершения 1."""
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["no_such.json", "out.bin"]), 1)


if __name__ == "__main__":
    unittest.main()
