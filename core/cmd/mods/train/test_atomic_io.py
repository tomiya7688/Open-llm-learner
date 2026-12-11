# 成果物の原子的な保存（atomic_io）の試験（U373）。
# {"責務":{"module":"正常時の内容と一時ファイルの後始末、途中失敗時に既存成果物が壊れないこと、JSON が従来の json.dump と同じことを確かめる"}}
import io
import json
import os
import tempfile
import unittest

import atomic_io


# {"責務":{"AtomicIoTest":"atomic_write・atomic_write_json・atomic_torch_save の試験"}}
class AtomicIoTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダを用意する"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name
        self.addCleanup(self._tmp.cleanup)

    # {"責務":{"_names":"一時フォルダ内のファイル名の一覧を返す"}}
    def _names(self):
        return sorted(os.listdir(self.dir))

    # {"責務":{"test_bytes_written_without_temp":"bytes が書かれ、一時ファイルが残らない"}}
    def test_bytes_written_without_temp(self):
        path = os.path.join(self.dir, "a.bin")
        atomic_io.atomic_write(path, b"hello")
        with open(path, "rb") as f:
            self.assertEqual(f.read(), b"hello")
        self.assertEqual(self._names(), ["a.bin"])

    # {"責務":{"test_failure_keeps_existing":"書き込み途中で例外が出ても既存の成果物は壊れず、一時ファイルも残らない"}}
    def test_failure_keeps_existing(self):
        path = os.path.join(self.dir, "a.bin")
        atomic_io.atomic_write(path, b"old")

        def broken(f):
            f.write(b"new-partial")
            raise RuntimeError("途中で失敗")

        with self.assertRaises(RuntimeError):
            atomic_io.atomic_write(path, broken)
        with open(path, "rb") as f:
            self.assertEqual(f.read(), b"old")
        self.assertEqual(self._names(), ["a.bin"])

    # {"責務":{"test_failure_without_existing":"既存が無い時に失敗しても、対象も一時ファイルも作られない"}}
    def test_failure_without_existing(self):
        path = os.path.join(self.dir, "b.bin")
        with self.assertRaises(ValueError):
            atomic_io.atomic_write(path, lambda f: (_ for _ in ()).throw(ValueError("失敗")))
        self.assertEqual(self._names(), [])

    # {"責務":{"test_json_same_as_json_dump":"JSON の内容が従来の json.dump（indent・sort_keys・ensure_ascii）と同じ"}}
    def test_json_same_as_json_dump(self):
        doc = {"b": "日本語", "a": [1, 2, {"z": None}]}
        path = os.path.join(self.dir, "c.json")
        atomic_io.atomic_write_json(path, doc, ensure_ascii=False, indent=2, sort_keys=True)
        buf = io.StringIO()
        json.dump(doc, buf, ensure_ascii=False, indent=2, sort_keys=True)
        with open(path, "rb") as f:
            self.assertEqual(f.read(), buf.getvalue().encode("utf-8"))
        self.assertEqual(self._names(), ["c.json"])

    # {"責務":{"test_torch_save_roundtrip":"torch.save の内容が読み戻せ、一時ファイルが残らない"}}
    def test_torch_save_roundtrip(self):
        try:
            import torch
        except ImportError:
            self.skipTest("torch がありません")
        path = os.path.join(self.dir, "model.pt")
        atomic_io.atomic_torch_save({"w": torch.arange(3)}, path)
        self.assertEqual(torch.load(path)["w"].tolist(), [0, 1, 2])
        self.assertEqual(self._names(), ["model.pt"])


if __name__ == "__main__":
    unittest.main()
