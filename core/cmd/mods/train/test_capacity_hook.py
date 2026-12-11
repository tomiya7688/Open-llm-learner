#!/usr/bin/env python3
# 容量の退避を保存先へ接続する CapacityHook（spill.py・U474）の試験。一時フォルダだけを使う。
# {"責務":{"CapacityHookTest":"保存の前に退避先の空きと上限を確かめ、超えても止めずに警告を返すこと、退避先が無い・書けない時は既存の保存先に書く旨を警告に入れることを確かめる"},
#  "処理":["退避先を一時フォルダに作る","before_save の返す書く先と警告を調べる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from collections import namedtuple
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spill  # noqa: E402

Usage = namedtuple("Usage", "total used free")


class CapacityHookTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"保存先と退避先の一時フォルダを作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.default = self.root / "out"
        self.default.mkdir()
        self.base = self.root / "spill"
        self.base.mkdir()

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _hook(self, limit=1000, **kw):
        # {"責務":{"_hook":"退避先つきの CapacityHook を作る"},"引数":{"limit":"上限","kw":"上書き"},"戻り値":{"hook":"CapacityHook"}}
        cfg = {"spill_dir": str(self.base), "spill_limit_bytes": limit}
        cfg.update(kw)
        return spill.CapacityHook(cfg, str(self.default))

    def test_no_spill_configured_uses_default_silently(self):
        # {"責務":{"test_no_spill_configured_uses_default_silently":"退避の設定が無ければ既存の保存先を返し、警告も出さない"}}
        r = spill.CapacityHook({}, str(self.default)).before_save("checkpoint", 10**9)
        self.assertEqual(r, {"dir": str(self.default), "spilled": False, "warnings": []})

    def test_within_limit_writes_to_spill_area(self):
        # {"責務":{"test_within_limit_writes_to_spill_area":"上限内なら、退避先の専用サブフォルダを書く先にし、警告は出さない"}}
        hook = self._hook()
        r = hook.before_save("checkpoint", 400)
        self.assertTrue(r["spilled"])
        self.assertEqual(r["warnings"], [])
        self.assertTrue(os.path.isdir(r["dir"]))
        self.assertEqual(os.path.dirname(r["dir"]), str(self.base))

    def test_over_limit_warns_and_falls_back_without_stopping(self):
        # {"責務":{"test_over_limit_warns_and_falls_back_without_stopping":"上限を超える保存は、例外にせず警告を出して既存の保存先を返す。同じ種類の再保存は置き換えとして数える"}}
        hook = self._hook(limit=1000)
        self.assertTrue(hook.before_save("checkpoint", 700)["spilled"])
        self.assertTrue(hook.before_save("checkpoint", 900)["spilled"])  # 置き換えなので 900 <= 1000
        r = hook.before_save("artifact", 300)  # 900 + 300 > 1000
        self.assertFalse(r["spilled"])
        self.assertEqual(r["dir"], str(self.default))
        self.assertEqual(len(r["warnings"]), 1)
        self.assertIn("上限", r["warnings"][0])
        self.assertIn("既存の保存先", r["warnings"][0])
        self.assertEqual(hook.before_save("artifact", 300)["warnings"], [])  # 同じ警告は繰り返さない

    def test_not_enough_free_space_warns(self):
        # {"責務":{"test_not_enough_free_space_warns":"退避先の空きが足りない時は、警告を出して既存の保存先を返す"}}
        hook = self._hook()
        with mock.patch("shutil.disk_usage", return_value=Usage(10**6, 10**6 - 50, 50)):
            r = hook.before_save("checkpoint", 100)
        self.assertFalse(r["spilled"])
        self.assertIn("空き 50", r["warnings"][0])

    def test_missing_or_unwritable_target_falls_back_with_note(self):
        # {"責務":{"test_missing_or_unwritable_target_falls_back_with_note":"退避先が無い・書けない・上限 0 の時は、保存を止めず既存の保存先を返し、その旨を警告に入れる"}}
        cases = [self._hook(spill_dir=str(self.root / "none")), self._hook(limit=0)]
        with mock.patch("os.access", return_value=False):
            cases.append(self._hook())
        for hook in cases:
            r = hook.before_save("checkpoint", 10)
            self.assertEqual(r["dir"], str(self.default))
            self.assertFalse(r["spilled"])
            self.assertTrue(any("既存の保存先に書きます" in w for w in r["warnings"]), r["warnings"])
            self.assertEqual(hook.before_save("checkpoint", 10)["warnings"], [])

    def test_bad_config_and_too_small_free_space_do_not_raise(self):
        # {"責務":{"test_bad_config_and_too_small_free_space_do_not_raise":"型の誤りや空き不足の設定でも、例外にせず警告つきで既存の保存先を返す"}}
        for kw in ({"spill_dir": 3}, {"spill_limit_bytes": -1}, {"spill_limit_bytes": 10**18}):
            r = self._hook(**kw).before_save("artifact", 10)
            self.assertEqual(r["dir"], str(self.default), kw)
            self.assertTrue(r["warnings"], kw)

    def test_hook_writes_nothing_outside_spill_subfolder(self):
        # {"責務":{"test_hook_writes_nothing_outside_spill_subfolder":"フックは保存先を決めるだけで、既存の保存先には何も書かない"}}
        self._hook().before_save("checkpoint", 10)
        self.assertEqual(os.listdir(self.default), [])
        self.assertEqual(len(os.listdir(self.base)), 1)


if __name__ == "__main__":
    unittest.main()
