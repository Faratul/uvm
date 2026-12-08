"""Тесты интерпретатора: память, чтение, запись и дамп."""

import contextlib
import io
import os
import tempfile
import unittest
from xml.etree.ElementTree import parse

from assembler import main as assembler_main
from interpreter import Machine, build_dump, main, split_commands
from isa import UvmError
from tests.helpers import example_path, run_example, run_program

ARRAY = [11, 22, 33, 44, 55]
SOURCE_START = 0
TARGET_START = 10


class MemoryCommandsTest(unittest.TestCase):
    """Проверка команд загрузки, чтения и записи."""

    def test_load_const(self):
        """Загрузка константы кладёт значение в аккумулятор."""
        machine = run_program([{"op": "load_const", "value": 414}])
        self.assertEqual(machine.acc, 414)

    def test_write(self):
        """Запись кладёт аккумулятор в память по адресу из поля B."""
        machine = run_program([
            {"op": "load_const", "value": 7},
            {"op": "write", "address": 196},
        ])
        self.assertEqual(machine.memory[196], 7)

    def test_read_uses_acc_plus_offset(self):
        """Чтение берёт значение по адресу acc + смещение."""
        machine = run_program([
            {"op": "load_const", "value": 99},
            {"op": "write", "address": 5},
            {"op": "load_const", "value": 3},
            {"op": "read", "offset": 2},
        ])
        self.assertEqual(machine.acc, 99)

    def test_address_out_of_memory(self):
        """Запись за пределы памяти данных вызывает ошибку."""
        with self.assertRaises(UvmError):
            run_program([{"op": "write", "address": 1 << 26}])

    def test_copy_array(self):
        """Программа копирует массив с одного адреса на другой."""
        machine = run_example("copy_array.json")
        source = machine.memory[SOURCE_START:SOURCE_START + len(ARRAY)]
        target = machine.memory[TARGET_START:TARGET_START + len(ARRAY)]
        self.assertEqual(source, ARRAY)
        self.assertEqual(target, ARRAY)


class MachineTest(unittest.TestCase):
    """Проверка устройства машины и файлового ввода-вывода."""

    def test_split_commands_wrong_size(self):
        """Файл с неполной командой вызывает ошибку."""
        with self.assertRaises(UvmError):
            split_commands(bytes(7))

    def test_unknown_opcode(self):
        """Неизвестный код операции вызывает ошибку."""
        with self.assertRaises(UvmError):
            Machine([bytes([1, 0, 0, 0, 0])]).run()

    def test_dump_xml(self):
        """Дамп содержит ячейки заданного диапазона."""
        machine = run_example("copy_array.json")
        root = build_dump(machine.memory, TARGET_START, TARGET_START + 1)
        cells = [(cell.get("address"), cell.get("value"))
                 for cell in root.iter("cell")]
        self.assertEqual(cells, [("10", "11"), ("11", "22")])

    def test_cli_writes_dump(self):
        """Интерпретатор из командной строки создаёт XML-файл."""
        source = example_path("copy_array.json")
        with tempfile.TemporaryDirectory() as folder:
            binary = os.path.join(folder, "copy.bin")
            dump = os.path.join(folder, "dump.xml")
            with contextlib.redirect_stdout(io.StringIO()):
                assembler_main([source, binary])
            status = main([binary, dump, "10", "14"])
            cells = parse(dump).getroot().findall("cell")
        self.assertEqual(status, 0)
        self.assertEqual([int(c.get("value")) for c in cells], ARRAY)

    def test_cli_bad_range(self):
        """Диапазон с началом больше конца даёт код завершения 1."""
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["any.bin", "dump.xml", "5", "1"]), 1)


if __name__ == "__main__":
    unittest.main()
