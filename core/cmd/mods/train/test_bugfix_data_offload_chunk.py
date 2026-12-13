#!/usr/bin/env python3
# 学習データの退避で、区間の長さが負の時に書かれないまま成功する不具合（U1010）の再現試験。
# {"責務":{"NegativeChunkTest":"区間の長さが負の時は退避せずに拒否し、0 は既定の長さとして扱うことを確かめる"},
#  "処理":["負の区間で put_tokens を呼び、DataOffloadError になることを確かめる","0 の区間は既定の長さで従来どおり書けることを確かめる"],
#  "副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import data_offload as do  # noqa: E402
import spill  # noqa: E402


class NegativeChunkTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに退避先を作る"},"副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.area = spill.SpillArea(self.tmp.name, 10 ** 9)

    # {"責務":{"tearDown":"一時フォルダを消す"},"副作用":{"ファイル":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"test_negative_chunk_is_refused_before_writing":"負の区間は退避の前に拒否し、何も書かないことを確かめる"},"副作用":"なし"}
    def test_negative_chunk_is_refused_before_writing(self):
        with self.assertRaises(do.DataOffloadError):
            do.put_tokens(self.area, torch.arange(10), chunk=-3)
        self.assertEqual(list(Path(self.tmp.name).rglob(f"{do.CHUNK_PREFIX}*")), [])

    # {"責務":{"test_zero_chunk_uses_default_and_reads_back":"0 は既定の長さとして扱い、読み戻しが元の値と一致することを確かめる"},"副作用":"なし"}
    def test_zero_chunk_uses_default_and_reads_back(self):
        tokens = torch.arange(10)
        store = do.put_tokens(self.area, tokens, chunk=0)
        self.assertEqual(store.chunk, do.DEFAULT_CHUNK)
        self.assertTrue(torch.equal(store.window(0, 10), tokens))


if __name__ == "__main__":
    unittest.main()
