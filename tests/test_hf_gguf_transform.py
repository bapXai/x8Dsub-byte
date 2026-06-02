import tempfile
import unittest
from pathlib import Path

from hf_gguf_transform import convert_directory_to_gguf, convert_path_to_gguf
from x8Dquanta import RATIO, load_gguf


class TestHfGgufTransform(unittest.TestCase):
    def test_local_directory_conversion(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "pytorch_model.bin").write_bytes(bytes(range(16)))
            (root / "config.json").write_text('{"model":"test"}')

            output = root / "converted.gguf"
            convert_directory_to_gguf(root, output)

            files, metadata = load_gguf(output)
            self.assertIn("data", files)
            self.assertIn("restored", files["data"])

    def test_local_file_conversion(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            file_path = root / "pytorch_model.bin"
            file_path.write_bytes(bytes(range(16)))

            output = root / "single.gguf"
            convert_path_to_gguf(file_path, output)

            files, metadata = load_gguf(output)
            self.assertIn("data", files)
            self.assertIn("restored", files["data"])


if __name__ == "__main__":
    unittest.main()
