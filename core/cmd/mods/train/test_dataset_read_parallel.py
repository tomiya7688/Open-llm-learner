# データ読み込みの並列化（read_files_parallel・read_dataset_bytes の workers）の試験。
import os
import tempfile
import unittest

import trainer
import textinput


class ReadParallelTest(unittest.TestCase):
    # 一時フォルダに .txt を作る。深い階層も混ぜる
    def make(self, tmp, count=12):
        os.makedirs(os.path.join(tmp, "sub"))
        for i in range(count):
            d = tmp if i % 2 == 0 else os.path.join(tmp, "sub")
            with open(os.path.join(d, f"f{i:02d}.txt"), "wb") as f:
                f.write((f"内容{i}\n" * (i + 1)).encode("utf-8"))

    def sequential(self, tmp):
        names = []
        for root, _d, files in os.walk(tmp):
            for n in files:
                names.append(os.path.relpath(os.path.join(root, n), tmp))
        parts = []
        for rel in sorted(names, key=lambda r: r.replace(os.sep, "/")):
            with open(os.path.join(tmp, rel), "rb") as f:
                parts.append(textinput.normalize(f.read(), textinput.accepted_kind(rel)))
        return b"\n".join(parts)

    def test_same_as_sequential_for_any_workers(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make(tmp)
            expected = self.sequential(tmp)
            for w in (None, 1, 2, 3, 8, 64):
                self.assertEqual(trainer.read_dataset_bytes(tmp, None, w), expected, w)

    def test_helper_keeps_input_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for i in range(10):
                p = os.path.join(tmp, f"{9 - i}.txt")
                with open(p, "wb") as f:
                    f.write(str(i).encode() * (i * 1000 + 1))
                paths.append(p)
            got = trainer.read_files_parallel(paths, 4)
            self.assertEqual(got, [open(p, "rb").read() for p in paths])
            self.assertEqual(trainer.read_files_parallel([]), [])

    def test_non_utf8_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make(tmp, 4)
            with open(os.path.join(tmp, "bad.md"), "wb") as f:
                f.write(b"\xff\xfe\x00bad")
            for w in (None, 1, 4):
                with self.assertRaises(trainer.InputError) as cm:
                    trainer.read_dataset_bytes(tmp, None, w)
                self.assertIn("UTF-8", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
