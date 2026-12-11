#!/usr/bin/env python3
# 容量の退避（CapacityHook）を定期保存へ接続した処理（U481）の試験。一時フォルダだけを使う。
# {"責務":{"CapacityWiringTest":"hook なしで従来どおり保存され、退避で警告が出て、SpillError でも学習が止まらず保存だけ見送られることを確かめる"},
#  "処理":["小さなモデルで save_periodic_checkpoint を直接呼ぶ","emit を差し替えて EVENT を集める"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import spill  # noqa: E402
import trainer  # noqa: E402

CFG = {"checkpoint_keep_best": True, "checkpoint_min_free_bytes": 0, "checkpoint_keep_last": 3, "checkpoint_max_bytes": 0}


class FakeHook:
    # {"責務":{"FakeHook":"before_save の返り値や例外を差し替える偽物の hook"}}
    def __init__(self, result=None, error=None):
        self.result, self.error, self.calls = result, error, []

    def before_save(self, kind, need):
        self.calls.append((kind, need))
        if self.error:
            raise self.error
        return self.result


class CapacityWiringTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと小さなモデルを用意する"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.out = os.path.join(self._tmp.name, "out")
        self.alt = os.path.join(self._tmp.name, "alt")
        os.makedirs(self.out)
        os.makedirs(self.alt)
        self.ckpt = os.path.join(self.out, "checkpoint.pt")
        self.model = torch.nn.Linear(2, 2)
        self.opt = torch.optim.SGD(self.model.parameters(), lr=0.1)
        self.events = []

    def tearDown(self):
        self._tmp.cleanup()

    def _save(self, hook=None):
        # {"責務":{"_save":"emit を差し替えて 1 回保存し、(保存したか, 警告の一覧) を返す"}}
        warnings = []
        with mock.patch.object(trainer, "emit", lambda n, d: self.events.append((n, d))):
            ok = trainer.save_periodic_checkpoint(self.out, self.ckpt, CFG, {}, warnings, self.model, self.opt, 5,
                                                  [{"loss": 1.0}], torch.Generator(), "sig", None, hook=hook)
        return ok, warnings

    def test_no_hook_saves_as_before(self):
        # {"責務":{"test_no_hook_saves_as_before":"hook なしで従来どおり保存先に書かれ、警告が出ない"}}
        ok, warnings = self._save()
        self.assertTrue(ok)
        self.assertTrue(os.path.exists(self.ckpt))
        self.assertEqual(warnings, [])
        self.assertEqual(self.events, [])

    def test_no_spill_hook_falls_back_with_warning(self):
        # {"責務":{"test_no_spill_hook_falls_back_with_warning":"退避先が使えない hook は既存の保存先に書き、警告を checkpoint_warning で出す"}}
        hook = spill.CapacityHook({"spill_dir": os.path.join(self._tmp.name, "none")}, self.out)
        ok, _ = self._save(hook)
        self.assertTrue(ok)
        self.assertTrue(os.path.exists(self.ckpt))
        self.assertTrue(any(n == "checkpoint_warning" for n, _ in self.events))

    def test_spilled_writes_generation_to_spill_dir(self):
        # {"責務":{"test_spilled_writes_generation_to_spill_dir":"退避が起きると世代ファイルは退避先に書かれ、警告が出れば checkpoint_warning になる"}}
        hook = FakeHook({"dir": self.alt, "spilled": True, "warnings": ["退避しました"]})
        ok, warnings = self._save(hook)
        self.assertTrue(ok)
        self.assertEqual(hook.calls[0][0], "checkpoint")
        self.assertTrue(any(f.endswith(".pt") for f in os.listdir(self.alt)))
        self.assertTrue(os.path.exists(self.ckpt))
        self.assertEqual(warnings, ["退避しました"])
        self.assertEqual(self.events[0][0], "checkpoint_warning")

    def test_spill_error_skips_save_without_raising(self):
        # {"責務":{"test_spill_error_skips_save_without_raising":"SpillError でも例外にならず、警告を出して保存だけ見送る"}}
        ok, warnings = self._save(FakeHook(error=spill.SpillError("満杯")))
        self.assertFalse(ok)
        self.assertFalse(os.path.exists(self.ckpt))
        self.assertEqual(len(warnings), 1)
        self.assertIn("見送り", warnings[0])
        self.assertEqual(self.events[0][0], "checkpoint_warning")

    def test_other_errors_still_raise(self):
        # {"責務":{"test_other_errors_still_raise":"SpillError 以外の例外は握りつぶさない"}}
        with self.assertRaises(RuntimeError):
            self._save(FakeHook(error=RuntimeError("x")))


if __name__ == "__main__":
    unittest.main()
