import os
import tempfile
import unittest

from x8Dquanta import RATIO, save_file, load_file, x8DSubByte


class TestX8DQuanta(unittest.TestCase):
    def test_compress_decompress_roundtrip(self):
        """Test universal compression for any data: multiply by 0.001, restore exactly."""
        data = bytes(range(10))
        compressed = x8DSubByte.compress(data)
        # Each byte scaled by 0.001 gives fractional
        expected = [b * 0.001 for b in data]
        self.assertEqual(compressed, expected)

        restored = x8DSubByte.decompress(compressed)
        self.assertEqual(restored, data)

    def test_save_file_raw_byte_storage(self):
        """Test that x8D Quanta storage preserves raw bytes exactly."""
        raw = bytes([i % 256 for i in range(RATIO)])
        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as tmp:
            filename = tmp.name

        try:
            save_file({"test": raw}, filename)
            saved = load_file(filename)

            self.assertEqual(len(saved), RATIO)
            self.assertEqual(saved, raw)
        finally:
            os.remove(filename)


if __name__ == "__main__":
    unittest.main()
