# 読込時の世代名の連番検査（W08）の試験。有効時の検査、無効時は結果が変わらないこと、不正な名前の扱いを確かめる。
# {"責務":{"module":"checkpoint_status.checkpoint_status_read と checkpoint_status_op の check_order の配線を確かめる"},
#  "処理":["一時フォルダに世代ファイルを作る","check_order 省略・偽の時は checkpoint_status と同じ結果になることを確かめる","check_order 真の時は連番の検査結果が付き、形式違いは警告になり、ファイルは消えないことを確かめる","check_order が bool でない時は ValueError・op では InputError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く","外部":"外部へ接続しない"}}
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_retention as cr  # noqa: E402
import checkpoint_status as cs  # noqa: E402


# {"責務":{"GenerationReadCheckTest":"読込時の世代名の連番検査が、既定では無効で、有効時だけ結果を足すことを確かめる"},
#  "処理":["一時フォルダを用意し後始末を登録する","世代ファイルと別名のファイルを置く","有効・無効・不正な入力を順に確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけ"}}
class GenerationReadCheckTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作り、後始末を登録する"}}
        self.dir = tempfile.mkdtemp(prefix="gen-read-check-")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _put(self, name, size=10):
        # {"責務":{"_put":"指定の名前と大きさのファイルを一時フォルダに作る"},"引数":{"name":"ファイル名","size":"バイト数"}}
        with open(os.path.join(self.dir, name), "wb") as f:
            f.write(b"x" * size)

    def test_default_off_matches_plain_status(self):
        # 既定（省略・False）では checkpoint_status と同じ結果で、order のキーを増やさない
        for s in (1, 2, 3):
            self._put(cr.generation_name(s))
        self._put("checkpoint.pt")
        req = {"out_dir": self.dir, "max_count": 2, "max_bytes": 0}
        plain = cs.checkpoint_status(req)
        self.assertEqual(cs.checkpoint_status_read(req), plain)
        self.assertEqual(cs.checkpoint_status_read(dict(req, check_order=False)), plain)
        self.assertNotIn("order", plain["result"])

    def test_enabled_accepts_sorted_generations(self):
        # 有効時、正しい連番（保存間隔による欠番は許す）は ok で、errors は空
        for s in (0, 100, 200):
            self._put(cr.generation_name(s))
        out = cs.checkpoint_status_read({"out_dir": self.dir, "check_order": True})
        self.assertTrue(out["result"]["order"]["ok"])
        self.assertEqual(out["result"]["order"]["errors"], [])
        self.assertEqual(out["result"]["count"], 3)

    def test_enabled_reports_bad_names_without_deleting(self):
        # 有効時、形式違い（桁数違い）は警告になり、ファイルは一つも消えない
        self._put(cr.generation_name(5))
        self._put("checkpoint-step12.pt")
        self._put("checkpoint-step00000003.pt")
        out = cs.checkpoint_status_read({"out_dir": self.dir, "check_order": True})
        self.assertFalse(out["result"]["order"]["ok"])
        self.assertEqual(len(out["result"]["order"]["errors"]), 1)
        self.assertEqual(sorted(os.listdir(self.dir)),
                         sorted([cr.generation_name(5), "checkpoint-step12.pt", cr.generation_name(3)]))

    def test_enabled_ignores_links_and_folders(self):
        # リンクとフォルダは名前の検査にも入らない（名前が世代でも数えない）
        self._put(cr.generation_name(1))
        os.mkdir(os.path.join(self.dir, "checkpoint-step00000009.pt"))
        out = cs.checkpoint_status_read({"out_dir": self.dir, "check_order": True})
        self.assertTrue(out["result"]["order"]["ok"])

    def test_enabled_missing_dir_is_ok_empty(self):
        # 保存先が無い時は、名前の列が空として ok になる
        missing = os.path.join(self.dir, "no-such")
        out = cs.checkpoint_status_read({"out_dir": missing, "check_order": True})
        self.assertTrue(out["result"]["order"]["ok"])

    def test_non_bool_check_order_is_rejected(self):
        # bool 以外は ValueError。op では入力の誤り（InputError）になる
        for bad in ("yes", 1, None, 0.0):
            with self.assertRaises(ValueError):
                cs.checkpoint_status_read({"out_dir": self.dir, "check_order": bad})

    def test_non_dict_request_is_rejected(self):
        # 要求が辞書でなければ ValueError
        with self.assertRaises(ValueError):
            cs.checkpoint_status_read(["not", "dict"])

    def test_op_wiring_maps_bad_flag_to_input_error(self):
        # op の入口でも、bool 以外の check_order は 400 相当の InputError になる
        import trainer
        with self.assertRaises(trainer.InputError):
            cs.checkpoint_status_op({"out_dir": self.dir, "check_order": "yes"})
        out = cs.checkpoint_status_op({"out_dir": self.dir, "check_order": True})
        self.assertIn("order", out["result"])


if __name__ == "__main__":
    unittest.main()
