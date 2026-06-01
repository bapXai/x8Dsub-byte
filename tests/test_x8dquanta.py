import os
import tempfile
import unittest

from x8Dquanta import LAW, RATIO, save_file, load_file, x8DSubByte


class TestX8DQuanta(unittest.TestCase):
    def test_compress_decompress_roundtrip(self):
        data = bytes(range(10))
        quanta = x8DSubByte.compress(data)
        self.assertEqual(quanta, [b * LAW for b in data])

        restored = x8DSubByte.decompress(quanta)
        self.assertEqual(restored, data)

    def test_save_file_1000_to_1_ratio(self):
        raw = bytes([i % 256 for i in range(RATIO)])
        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as tmp:
            filename = tmp.name

        try:
            save_file({"test": raw}, filename)
            saved = load_file(filename)

            self.assertEqual(len(saved), 1)
            self.assertEqual(saved[0], sum(raw) % 256)
        finally:
            os.remove(filename)


if __name__ == "__main__":
    unittest.main()
