#!/usr/bin/env python3
# checkpoint_store.split_file の区間の大きさが 0 の時に、部分が作られないまま保存が成功する不具合（U1010）の再現試験。
# {"責務":{"ChunkZeroTest":"区間の大きさが 1 未満の時は ValueError で拒否し、正の大きさでは従来どおり分けることを確かめる"},
#  "処理":["大きさ 0 と負の数で split_file を呼び、ValueError になることを確かめる","大きさ 1 では内容が一致する部分に分かれることを確かめる"],
#  "副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_store as cs  # noqa: E402


class ChunkZeroTest(unittest.TestCase):
    # {"責務":{"setUp":"元のファイルと部分の置き場所を一時フォルダに作る"},"副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.src = Path(self.tmp.name, "snapshot.pt")
        self.src.write_bytes(b"abcdef")
        self.dst = Path(self.tmp.name, "parts")
        self.dst.mkdir()

    # {"責務":{"tearDown":"一時フォルダを消す"},"副作用":{"ファイル":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"test_zero_chunk_is_refused":"大きさ 0 は部分が一つも作られる前に ValueError にする"},"副作用":"なし"}
    def test_zero_chunk_is_refused(self):
        with self.assertRaises(ValueError):
            cs.split_file(str(self.src), str(self.dst), 0)
        self.assertEqual(list(self.dst.iterdir()), [])

    # {"責務":{"test_negative_chunk_is_refused":"負の大きさも ValueError にする"},"副作用":"なし"}
    def test_negative_chunk_is_refused(self):
        with self.assertRaises(ValueError):
            cs.split_file(str(self.src), str(self.dst), -1)

    # {"責務":{"test_one_byte_chunks_round_trip":"大きさ 1 では 6 個の部分に分かれ、連結すると元の内容と一致することを確かめる"},"副作用":"なし"}
    def test_one_byte_chunks_round_trip(self):
        parts = cs.split_file(str(self.src), str(self.dst), 1)
        self.assertEqual(len(parts), 6)
        joined = b"".join((self.dst / p["name"]).read_bytes() for p in parts)
        self.assertEqual(joined, b"abcdef")


if __name__ == "__main__":
    unittest.main()
