"""Тесты тестовой задачи: bswap над вектором длины 7 на месте."""

import struct
import unittest

from tests.helpers import run_example

VECTOR_LENGTH = 7

VECTORS = {
    "bswap_vector_1.json": [1, 2, 3, 4, 5, 6, 7],
    "bswap_vector_2.json": [0, 255, 256, 4660, 65535, 65536, 1048575],
    "bswap_vector_3.json": [
        100000, 200000, 300000, 400000, 500000, 600000, 700000],
}


def expected_swap(number):
    """Эталон: переворачивает байты числа средствами struct."""
    return struct.unpack(">I", struct.pack("<I", number))[0]


class VectorTest(unittest.TestCase):
    """Проверка трёх программ над разными данными."""

    def test_vectors_are_swapped_in_place(self):
        """Каждый элемент вектора заменён результатом bswap."""
        for name, vector in VECTORS.items():
            with self.subTest(program=name):
                machine = run_example(name)
                result = machine.memory[:VECTOR_LENGTH]
                self.assertEqual(result, [expected_swap(x) for x in vector])

    def test_memory_after_vector_is_untouched(self):
        """Память за пределами вектора остаётся нулевой."""
        for name in VECTORS:
            with self.subTest(program=name):
                machine = run_example(name)
                self.assertEqual(machine.memory[VECTOR_LENGTH], 0)


if __name__ == "__main__":
    unittest.main()
