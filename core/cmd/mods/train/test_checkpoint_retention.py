#!/usr/bin/env python3
# チェックポイントの保持上限（U441）の試験。
# {"責務":{"module":"個数・容量・最良・最新・見知らぬファイル・警告・空き下限・設定の検査を確かめる"},
#  "処理":["世代ファイルを直接作って保持の関数を確かめる","小さな学習で定期保存の結果を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import json
import os
import shutil
import sys
import tempfile
import unittest
from collections import namedtuple
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_retention as cr  # noqa: E402

Usage = namedtuple("Usage", "total used free")


# {"責務":{"RetentionBase":"一時フォルダに世代ファイルを作る土台"}}
class RetentionBase(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"}}
        self.dir = tempfile.mkdtemp(prefix="ckpt-ret-")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def make(self, step, size=100):
        # {"責務":{"make":"指定の大きさの世代ファイルを作る"},"引数":{"step":"反復数","size":"バイト数"},"戻り値":{"path":"パス"}}
        path = os.path.join(self.dir, cr.generation_name(step))
        with open(path, "wb") as f:
            f.write(b"x" * size)
        return path

    def steps(self):
        # {"責務":{"steps":"残っている世代の反復数"},"戻り値":{"steps":"昇順の一覧"}}
        return [g[0] for g in cr.list_generations(self.dir)]


# {"責務":{"RetentionTest":"保持の関数の振る舞いを確かめる"}}
class RetentionTest(RetentionBase):
    def test_keep_last_removes_oldest(self):
        # {"責務":{"test_keep_last_removes_oldest":"個数の上限を超えたら古い順に消える"}}
        for s in (10, 20, 30, 40, 50):
            self.make(s)
        r = cr.enforce_retention(self.dir, 3, 0, False, {})
        self.assertEqual(self.steps(), [30, 40, 50])
        self.assertEqual(r["deleted"], [10, 20])
        self.assertEqual(r["warnings"], [])

    def test_max_bytes_removes_until_fit(self):
        # {"責務":{"test_max_bytes_removes_until_fit":"合計容量の上限を超えたら、収まるまで古い順に消える"}}
        for s in (10, 20, 30, 40):
            self.make(s, 100)
        cr.enforce_retention(self.dir, 10, 250, False, {})
        self.assertEqual(self.steps(), [30, 40])

    def test_best_is_kept(self):
        # {"責務":{"test_best_is_kept":"最良の損失の世代は古くても消えない"}}
        for s in (10, 20, 30, 40):
            self.make(s)
        losses = {10: 0.5, 20: 2.0, 30: 1.5, 40: 1.0}
        cr.enforce_retention(self.dir, 2, 0, True, losses)
        self.assertEqual(self.steps(), [10, 40])  # 最新 40 と最良 10 が残る

    def test_best_not_kept_when_disabled(self):
        # {"責務":{"test_best_not_kept_when_disabled":"keep_best が偽なら最良も古い順に消える"}}
        for s in (10, 20, 30):
            self.make(s)
        cr.enforce_retention(self.dir, 1, 0, False, {10: 0.1, 20: 1.0, 30: 2.0})
        self.assertEqual(self.steps(), [30])

    def test_latest_is_kept_even_with_tiny_limit(self):
        # {"責務":{"test_latest_is_kept_even_with_tiny_limit":"容量の上限が小さくても最新は残り、警告が付く"}}
        self.make(10)
        self.make(20)
        r = cr.enforce_retention(self.dir, 3, 10, False, {})
        self.assertEqual(self.steps(), [20])
        self.assertEqual(len(r["warnings"]), 1)

    def test_unknown_files_are_not_deleted(self):
        # {"責務":{"test_unknown_files_are_not_deleted":"見知らぬファイル・似た名前・フォルダは消えない"}}
        strangers = ["notes.txt", "checkpoint-step12.pt", "checkpoint-step00000010.pt.bak", "model.pt", "checkpoint.pt"]
        for n in strangers:
            Path(self.dir, n).write_bytes(b"keep")
        os.mkdir(os.path.join(self.dir, "checkpoint-step00000099.pt"))
        for s in (10, 20, 30):
            self.make(s)
        cr.enforce_retention(self.dir, 1, 0, False, {})
        for n in strangers:
            self.assertTrue(os.path.exists(os.path.join(self.dir, n)), n)
        self.assertTrue(os.path.isdir(os.path.join(self.dir, "checkpoint-step00000099.pt")))
        self.assertEqual(self.steps(), [30])

    def test_undeletable_warns_and_continues(self):
        # {"責務":{"test_undeletable_warns_and_continues":"消せない時は警告を残し、例外にしない"}}
        for s in (10, 20, 30):
            self.make(s)
        with mock.patch.object(cr.os, "remove", side_effect=OSError("denied")):
            r = cr.enforce_retention(self.dir, 1, 0, False, {})
        self.assertEqual(self.steps(), [10, 20, 30])
        self.assertTrue(r["warnings"])

    def test_hardlink_counted_once(self):
        # {"責務":{"test_hardlink_counted_once":"checkpoint.pt が世代ファイルと同じ実体なら容量を二重に数えない"}}
        p = self.make(10, 100)
        cr.link_or_copy(p, os.path.join(self.dir, cr.LATEST_NAME))
        self.assertEqual(cr.total_bytes(self.dir, cr.list_generations(self.dir)), 100)

    def test_remove_generations_only_own(self):
        # {"責務":{"test_remove_generations_only_own":"開始時の掃除は世代ファイルだけを消す"}}
        self.make(10)
        Path(self.dir, "other.pt").write_bytes(b"1")
        self.assertEqual(cr.remove_generations(self.dir), 1)
        self.assertTrue(os.path.exists(os.path.join(self.dir, "other.pt")))


# {"責務":{"FreeSpaceTest":"保存直前の空き下限の検査を、disk_usage のモックで確かめる"}}
class FreeSpaceTest(RetentionBase):
    def test_zero_means_no_check(self):
        # {"責務":{"test_zero_means_no_check":"下限 0 は disk_usage を呼ばない"}}
        with mock.patch.object(cr.shutil, "disk_usage") as du:
            r = cr.ensure_free_space(self.dir, 0, True, {})
        du.assert_not_called()
        self.assertEqual(r["warnings"], [])

    def test_enough_free_deletes_nothing(self):
        # {"責務":{"test_enough_free_deletes_nothing":"空きが足りていれば何も消さない"}}
        self.make(10)
        with mock.patch.object(cr.shutil, "disk_usage", return_value=Usage(10 ** 9, 0, 10 ** 9)):
            r = cr.ensure_free_space(self.dir, 1000, True, {})
        self.assertEqual(r["deleted"], [])
        self.assertEqual(self.steps(), [10])

    def test_short_free_deletes_oldest_not_protected(self):
        # {"責務":{"test_short_free_deletes_oldest_not_protected":"空きが足りない時、消した分を見込んで古い順に消し、最新と最良は残す"}}
        for s in (10, 20, 30, 40):
            self.make(s, 500)
        losses = {10: 0.1, 20: 3.0, 30: 2.0, 40: 1.0}
        with mock.patch.object(cr.shutil, "disk_usage", return_value=Usage(10 ** 9, 0, 100)):
            r = cr.ensure_free_space(self.dir, 1100, True, losses)  # 100 + 500 + 500 = 1100 で足りる
        self.assertEqual(r["deleted"], [20, 30])
        self.assertEqual(self.steps(), [10, 40])
        self.assertEqual(r["warnings"], [])

    def test_still_short_warns(self):
        # {"責務":{"test_still_short_warns":"消しても足りなければ警告を残す"}}
        self.make(10, 10)
        with mock.patch.object(cr.shutil, "disk_usage", return_value=Usage(10 ** 9, 0, 5)):
            r = cr.ensure_free_space(self.dir, 10 ** 6, True, {})
        self.assertEqual(self.steps(), [10])
        self.assertEqual(len(r["warnings"]), 1)

    def test_disk_usage_failure_skips_with_warning(self):
        # {"責務":{"test_disk_usage_failure_skips_with_warning":"空きを取れない時は検査を省き、警告を残す"}}
        self.make(10)
        with mock.patch.object(cr.shutil, "disk_usage", side_effect=OSError("no")):
            r = cr.ensure_free_space(self.dir, 1000, True, {})
        self.assertIsNone(r["free_bytes"])
        self.assertEqual(len(r["warnings"]), 1)
        self.assertEqual(self.steps(), [10])



# {"責務":{"PlanRetentionTest":"plan_retention の件数上限・バイト上限・最新保護・空・エラー系を確かめる"},
#  "処理":["純粋関数なので一時フォルダを使わず、入力と戻り値だけを比べる"],
#  "引数":{},"戻り値":{},"副作用":{}}
class PlanRetentionTest(unittest.TestCase):
    def cp(self, name, step, size=100):
        # {"責務":{"cp":"試験用のチェックポイント1件を作る"},"引数":{"name":"名前","step":"反復数","size":"バイト数"},"戻り値":{"item":"dict"}}
        return {"name": name, "step": step, "bytes": size}

    def test_max_count_keeps_newest(self):
        # {"責務":{"test_max_count_keeps_newest":"件数の上限で新しい順に残り、古いものが削除対象になる"}}
        items = [self.cp("c10", 10), self.cp("c30", 30), self.cp("c20", 20), self.cp("c40", 40)]
        plan = cr.plan_retention(items, 2, 10 ** 9)
        self.assertEqual(plan["keep"], ["c40", "c30"])
        self.assertEqual(plan["delete"], ["c20", "c10"])

    def test_max_bytes_limits_total(self):
        # {"責務":{"test_max_bytes_limits_total":"合計バイトの上限まで新しい順に残し、超える分を削除する"}}
        items = [self.cp("a", 1, 100), self.cp("b", 2, 100), self.cp("c", 3, 100), self.cp("d", 4, 100)]
        plan = cr.plan_retention(items, 10, 250)
        self.assertEqual(plan["keep"], ["d", "c"])
        self.assertEqual(plan["delete"], ["b", "a"])

    def test_latest_kept_even_when_over_max_bytes(self):
        # {"責務":{"test_latest_kept_even_when_over_max_bytes":"最新 1 件は max_bytes を超えても必ず残る"}}
        items = [self.cp("old", 1, 10), self.cp("new", 2, 500)]
        plan = cr.plan_retention(items, 5, 100)
        self.assertEqual(plan["keep"], ["new"])
        self.assertEqual(plan["delete"], ["old"])

    def test_sorted_by_step_not_input_order(self):
        # {"責務":{"test_sorted_by_step_not_input_order":"入力の順ではなく step の新しい順で判定する"}}
        items = [self.cp("s5", 5), self.cp("s9", 9), self.cp("s1", 1)]
        plan = cr.plan_retention(items, 2, 10 ** 9)
        self.assertEqual(plan["keep"], ["s9", "s5"])
        self.assertEqual(plan["delete"], ["s1"])

    def test_everything_fits_deletes_nothing(self):
        # {"責務":{"test_everything_fits_deletes_nothing":"上限内なら全て残り、削除は空"}}
        items = [self.cp("a", 1, 10), self.cp("b", 2, 10)]
        plan = cr.plan_retention(items, 2, 20)
        self.assertEqual(plan, {"keep": ["b", "a"], "delete": []})

    def test_empty_input(self):
        # {"責務":{"test_empty_input":"空の一覧は keep・delete とも空になる"}}
        self.assertEqual(cr.plan_retention([], 1, 1), {"keep": [], "delete": []})

    def test_invalid_limits_raise(self):
        # {"責務":{"test_invalid_limits_raise":"上限が int でない・bool・1 未満なら ValueError"}}
        ok = [self.cp("a", 1)]
        for count, size in ((0, 10), (1, 0), (True, 10), (1, False), (1.0, 10), (1, "10"), (None, 10)):
            with self.assertRaises(ValueError, msg=f"{count},{size}"):
                cr.plan_retention(ok, count, size)

    def test_invalid_checkpoints_raise(self):
        # {"責務":{"test_invalid_checkpoints_raise":"checkpoints の型・要素の型や値・名前の重複が不正なら ValueError"}}
        bad_lists = [
            "not-a-list",
            [("a", 1, 1)],
            [{"name": "", "step": 1, "bytes": 1}],
            [{"name": 3, "step": 1, "bytes": 1}],
            [{"name": "a", "step": True, "bytes": 1}],
            [{"name": "a", "step": "1", "bytes": 1}],
            [{"name": "a", "step": 1, "bytes": -1}],
            [{"name": "a", "step": 1, "bytes": False}],
            [{"name": "a", "step": 1}],
            [{"name": "a", "step": 1, "bytes": 1}, {"name": "a", "step": 2, "bytes": 1}],
        ]
        for bad in bad_lists:
            with self.assertRaises(ValueError, msg=repr(bad)):
                cr.plan_retention(bad, 1, 10)

try:
    import torch  # noqa: F401
    import trainer
    HAVE_TORCH = True
except ImportError:
    HAVE_TORCH = False


# {"責務":{"SettingsTest":"設定の型と範囲の検査を確かめる"}}
@unittest.skipUnless(HAVE_TORCH, "PyTorch が必要")
class SettingsTest(unittest.TestCase):
    def cfg(self, **kw):
        # {"責務":{"cfg":"検査を通る最小の入力に上書きを足して settings に渡す"},"引数":{"kw":"上書き"},"戻り値":{"cfg":"検査済みの設定"}}
        return trainer.settings(dict(kw))

    def test_defaults(self):
        # {"責務":{"test_defaults":"既定値を確かめる"}}
        c = self.cfg()
        self.assertEqual((c["checkpoint_keep_last"], c["checkpoint_max_bytes"], c["checkpoint_keep_best"],
                          c["checkpoint_min_free_bytes"]), (3, 0, True, 0))

    def test_rejections(self):
        # {"責務":{"test_rejections":"0 以下の個数・負や型違いの容量・真偽以外を拒否する"}}
        for kw in ({"checkpoint_keep_last": 0}, {"checkpoint_keep_last": -1}, {"checkpoint_keep_last": 1.5},
                   {"checkpoint_keep_last": True}, {"checkpoint_max_bytes": -1}, {"checkpoint_max_bytes": "9"},
                   {"checkpoint_min_free_bytes": -5}, {"checkpoint_min_free_bytes": 1.0},
                   {"checkpoint_keep_best": 1}, {"checkpoint_keep_best": "yes"}):
            with self.assertRaises(trainer.InputError, msg=str(kw)):
                self.cfg(**kw)


# {"責務":{"TrainRetentionTest":"小さな学習で、定期保存の保持と警告・継続を確かめる"}}
@unittest.skipUnless(HAVE_TORCH, "PyTorch が必要")
class TrainRetentionTest(unittest.TestCase):
    def run_train(self, **kw):
        # {"責務":{"run_train":"小さな学習を実行する"},"引数":{"kw":"設定の上書き"},"戻り値":{"result":"学習の結果"}}
        data = os.path.join(self.dir, "data.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcdefghij" * 300)
        out = os.path.join(self.dir, "out")
        s = {"steps": 12, "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16, "batch_size": 4,
             "log_every": 1, "checkpoint_every": 2, "device": "cpu"}
        s.update(kw)
        res = trainer.train({"dataset": data, "out_dir": out, "skip_hardware_check": True, **s})
        self.out = out
        return res

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"}}
        self.dir = tempfile.mkdtemp(prefix="ckpt-train-")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_keep_last_in_training(self):
        # {"責務":{"test_keep_last_in_training":"学習の最後に世代が keep_last 個以下で、最新の保存が残る"}}
        res = self.run_train(checkpoint_keep_last=2, checkpoint_keep_best=False)
        self.assertEqual([g[0] for g in cr.list_generations(self.out)], [8, 10])
        self.assertTrue(os.path.exists(os.path.join(self.out, "checkpoint.pt")))
        self.assertEqual(res["checkpoint_warnings"], [])

    def test_training_continues_when_limit_unreachable(self):
        # {"責務":{"test_training_continues_when_limit_unreachable":"容量の上限に収まらなくても学習は完走し、警告が結果に残る"}}
        res = self.run_train(checkpoint_max_bytes=1)
        self.assertEqual(res["steps"], 12)
        self.assertTrue(res["checkpoint_warnings"])
        self.assertTrue(os.path.exists(os.path.join(self.out, "model.pt")))

    def test_disk_usage_failure_in_training(self):
        # {"責務":{"test_disk_usage_failure_in_training":"空きを取れなくても学習は完走し、警告が残る"}}
        with mock.patch.object(cr.shutil, "disk_usage", side_effect=OSError("no")):
            res = self.run_train(checkpoint_min_free_bytes=1000)
        self.assertTrue(any("空き" in w for w in res["checkpoint_warnings"]))


if __name__ == "__main__":
    unittest.main()
