# 保持の結果の op（checkpoint_retention_op）の試験。読むだけで、ファイルを消さないことも確かめる。

import os
import shutil
import tempfile
import unittest

import checkpoint_retention_op as cro


# {"責務":{"CheckpointRetentionOpTest":"checkpoint_retention_op が残す・消す の計画を返し、上限の誤りを拒み、未知のキーを無視することを試験する"},"処理":["通常の計画（件数の上限で古いものを消す候補にする）を確かめる","上限 0 を ValueError にすることを確かめる","未知のキーが結果を変えないことを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダだけを作って消す"}}
class CheckpointRetentionOpTest(unittest.TestCase):
    # {"責務":"一時フォルダに、反復数の違う世代ファイルと別名のファイルを置く","処理":["checkpoint-step00000001.pt から 00000003.pt を 10 バイトずつ書く","checkpoint.pt と notes.txt も置く（計画の対象外）"],"引数":[],"戻り値":"一時フォルダのパス","副作用":{"対象":"一時フォルダの中のファイル"}}
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        for step in (1, 2, 3):
            with open(os.path.join(self.dir, f"checkpoint-step{step:08d}.pt"), "wb") as f:
                f.write(b"x" * 10)
        for name in ("checkpoint.pt", "notes.txt"):
            with open(os.path.join(self.dir, name), "wb") as f:
                f.write(b"x" * 10)

    # {"責務":"試験の後に一時フォルダを消す","処理":["フォルダ全体を消す"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    # {"責務":"件数の上限 2 で、最新 2 件を残し最も古い 1 件を削除候補にすることを確かめ、ファイルが残ることも確かめる","処理":["op を呼ぶ","keep と delete の名前を比べる","世代ファイルが 3 つとも残ることを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_normal_plan_keeps_newest_and_deletes_oldest(self):
        r = cro.checkpoint_retention_op({"out_dir": self.dir, "max_count": 2, "max_bytes": 1000})["result"]
        self.assertEqual(r["keep"], ["checkpoint-step00000003.pt", "checkpoint-step00000002.pt"])
        self.assertEqual(r["delete"], ["checkpoint-step00000001.pt"])
        self.assertEqual((r["max_count"], r["max_bytes"]), (2, 1000))
        for step in (1, 2, 3):
            self.assertTrue(os.path.isfile(os.path.join(self.dir, f"checkpoint-step{step:08d}.pt")))

    # {"責務":"上限が 0（件数も容量も）の要求は ValueError になり、計画を返さないことを確かめる","処理":["max_count 0 を拒む","max_bytes 0 を拒む"],"引数":[],"戻り値":[],"副作用":{"対象":"なし"}}
    def test_zero_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            cro.checkpoint_retention_read({"out_dir": self.dir, "max_count": 0, "max_bytes": 1000})
        with self.assertRaises(ValueError):
            cro.checkpoint_retention_read({"out_dir": self.dir, "max_count": 2, "max_bytes": 0})

    # {"責務":"未知のキーを足しても結果が変わらないことを確かめる","処理":["未知のキーを足した要求と足さない要求の結果を比べる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_unknown_key_is_ignored(self):
        base = {"out_dir": self.dir, "max_count": 2, "max_bytes": 1000}
        plain = cro.checkpoint_retention_read(base)
        with_extra = cro.checkpoint_retention_read(dict(base, unknown_key="zzz", keep_best=True))
        self.assertEqual(plain, with_extra)


if __name__ == "__main__":
    unittest.main()
