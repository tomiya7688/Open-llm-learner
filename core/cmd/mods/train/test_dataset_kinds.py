#!/usr/bin/env python3
# 学習データの種類の絞り込み（U314）を確かめる試験。フォルダに .txt・.md・.py を置き、種類ごとに読む内容を見る。
# {"責務":{"DatasetKindsTest":"kinds で指定した種類のファイルだけが読まれ、知らない種類や配列でない指定は拒否されること"},
#  "処理":["txt・md・py を一時フォルダに置く","種類を絞って読み、含まれる内容を見る","不正な指定を拒否されることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class DatasetKindsTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに .txt・.md・.py を一つずつ置く"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        (self.dir / "a.txt").write_text("TXTBODY\n", encoding="utf-8")
        (self.dir / "b.md").write_text("# MDBODY\n", encoding="utf-8")
        (self.dir / "c.py").write_text("print('PYBODY')\n", encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_kinds_select_only_their_files(self):
        # {"責務":{"test_kinds_select_only_their_files":"種類を絞ると、その種類のファイルの内容だけが読まれる"}}
        md = trainer.read_dataset_bytes(str(self.dir), {"markdown"}).decode("utf-8")
        self.assertIn("MDBODY", md)
        self.assertNotIn("TXTBODY", md)
        self.assertNotIn("PYBODY", md)
        both = trainer.read_dataset_bytes(str(self.dir), {"text", "code"}).decode("utf-8")
        self.assertIn("TXTBODY", both)
        self.assertIn("PYBODY", both)
        self.assertNotIn("MDBODY", both)
        all_kinds = trainer.read_dataset_bytes(str(self.dir)).decode("utf-8")
        self.assertIn("MDBODY", all_kinds)

    def test_bad_kinds_are_refused(self):
        # {"責務":{"test_bad_kinds_are_refused":"知らない種類・空の配列・配列でない指定を拒否する"}}
        for bad in (["pdf"], [], "text", [1]):
            with self.assertRaises(trainer.InputError):
                trainer.dataset_kinds({"dataset_kinds": bad})
        self.assertIsNone(trainer.dataset_kinds({}))
        self.assertEqual(trainer.dataset_kinds({"dataset_kinds": ["code"]}), {"code"})


if __name__ == "__main__":
    unittest.main()
