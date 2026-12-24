# チェックポイントの件数・容量・上限の op（checkpoint_status。Z116）の試験。読むだけで、ファイルを消さないことも確かめる。
import os
import tempfile
import unittest

import checkpoint_status as cs


# {"責務":{"CheckpointStatusTest":"checkpoint_status が件数・合計容量・消す候補を返し、ファイルを消さないことを試験する"},"処理":["保存先が無い時・空の時・上限なしの時を確かめる","上限つきの時の消す候補と、ファイルが残ることを確かめる","不正な入力を ValueError にすることを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダだけを作って消す"}}
class CheckpointStatusTest(unittest.TestCase):
    # {"責務":"一時フォルダに、名前・更新時刻・大きさの違うチェックポイントを置く","処理":["checkpoint.pt と checkpoint-stepNNN.pt を書く","名前の合わない別ファイルも置く"],"引数":[],"戻り値":"一時フォルダのパス","副作用":{"対象":"一時フォルダの中のファイル"}}
    def _make(self):
        d = tempfile.mkdtemp()
        for name, size, mtime in [("checkpoint-step00000001.pt", 10, 1000), ("checkpoint-step00000002.pt", 20, 2000),
                                  ("checkpoint-step00000003.pt", 30, 3000), ("notes.txt", 5, 4000)]:
            path = os.path.join(d, name)
            with open(path, "wb") as f:
                f.write(b"x" * size)
            os.utime(path, (mtime, mtime))
        return d

    # {"責務":"保存先が無い・空の時は 0 件を返し、上限なしでは消す候補が無いことを確かめる","処理":["存在しないフォルダで 0 件を返す","上限 0 で over が偽になる"],"引数":[],"戻り値":[],"副作用":{"対象":"なし"}}
    def test_missing_dir_and_no_cap(self):
        r = cs.checkpoint_status({"out_dir": os.path.join(tempfile.gettempdir(), "no-such-dir-z116"), "max_count": 0, "max_bytes": 0})["result"]
        self.assertEqual((r["count"], r["total_bytes"], r["delete"], r["over"]), (0, 0, [], False))

    # {"責務":"件数と合計容量を数え、上限を超えた時の消す候補（古い順）を返し、ファイルは消さないことを確かめる","処理":["上限なしで 3 件・60 バイトを返す","件数 2 で最も古い一件を候補にする","ファイルが全部残ることを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_counts_and_candidates_keep_files(self):
        d = self._make()
        r = cs.checkpoint_status({"out_dir": d, "max_count": 0, "max_bytes": 0})["result"]
        self.assertEqual((r["count"], r["total_bytes"]), (3, 60))
        r2 = cs.checkpoint_status({"out_dir": d, "max_count": 2, "max_bytes": 0})["result"]
        self.assertEqual(r2["delete"], ["checkpoint-step00000001.pt"])
        self.assertTrue(r2["over"])
        self.assertEqual(sorted(n for n in os.listdir(d)), sorted(["checkpoint-step00000001.pt", "checkpoint-step00000002.pt", "checkpoint-step00000003.pt", "notes.txt"]))

    # {"責務":"不正な入力（空の保存先・負の上限・bool・要求が辞書でない）を ValueError にすることを確かめる","処理":["各不正値を渡して例外を確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"なし"}}
    def test_rejects_bad_input(self):
        bad = [{"out_dir": "", "max_count": 0, "max_bytes": 0}, {"out_dir": "a", "max_count": -1, "max_bytes": 0},
               {"out_dir": "a", "max_count": True, "max_bytes": 0}, {"out_dir": "a", "max_count": 0, "max_bytes": "1"}, ["a"]]
        for req in bad:
            with self.subTest(req=req):
                with self.assertRaises(ValueError):
                    cs.checkpoint_status(req)


# {"責務":{"CheckpointStatusFieldsTest":"checkpoint_status の has_checkpoint と step（Z222）を試験する"},"処理":["無い・空の保存先で has_checkpoint が偽、step が null になることを確かめる","複数の世代で step が最大の番号になることを確かめる","関係の無いファイルを数えず、step に反映しないことを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダだけを作って消す"}}
class CheckpointStatusFieldsTest(unittest.TestCase):
    # {"責務":"一時フォルダに指定の名前の空ファイルを置く","処理":["各名前でファイルを作る"],"引数":{"names":"置く名前の列"},"戻り値":"一時フォルダのパス","副作用":{"対象":"一時フォルダの中のファイル"}}
    def _touch(self, names):
        d = tempfile.mkdtemp()
        for name in names:
            with open(os.path.join(d, name), "wb") as f:
                f.write(b"x")
        return d

    # {"責務":"保存先が無い・空の時は has_checkpoint が偽、step が null になることを確かめる","処理":["存在しないフォルダで確かめる","空のフォルダで確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"なし"}}
    def test_no_checkpoints(self):
        missing = os.path.join(tempfile.gettempdir(), "no-such-dir-z222")
        for d in [missing, tempfile.mkdtemp()]:
            with self.subTest(d=d):
                r = cs.checkpoint_status({"out_dir": d})["result"]
                self.assertIs(r["has_checkpoint"], False)
                self.assertIsNone(r["step"])
                self.assertEqual(r["count"], 0)

    # {"責務":"複数の世代がある時に step が最大の番号を返し、has_checkpoint が真になることを確かめる","処理":["step 1・2・3 を置いて step が 3 になることを確かめる","checkpoint.pt だけの時は番号が無いので step が null になることを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_several_checkpoints_return_largest_step(self):
        d = self._touch(["checkpoint-step00000002.pt", "checkpoint-step00000010.pt", "checkpoint-step00000003.pt"])
        r = cs.checkpoint_status({"out_dir": d})["result"]
        self.assertIs(r["has_checkpoint"], True)
        self.assertEqual(r["step"], 10)
        d2 = self._touch(["checkpoint.pt"])
        r2 = cs.checkpoint_status({"out_dir": d2})["result"]
        self.assertIs(r2["has_checkpoint"], True)
        self.assertIsNone(r2["step"])

    # {"責務":"名前の合わないファイル（notes.txt や .bak など）を数えず、step にも反映しないことを確かめる","処理":["notes.txt と .bak の名前を置いて 0 件・null になることを確かめる","既存のキーが変わらないことを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_unrelated_file_is_ignored(self):
        d = self._touch(["notes.txt", "checkpoint-step00000007.pt.bak"])
        r = cs.checkpoint_status({"out_dir": d, "max_count": 0, "max_bytes": 0})["result"]
        self.assertIs(r["has_checkpoint"], False)
        self.assertIsNone(r["step"])
        self.assertEqual((r["count"], r["total_bytes"], r["delete"], r["over"]), (0, 0, [], False))


if __name__ == "__main__":
    unittest.main()
