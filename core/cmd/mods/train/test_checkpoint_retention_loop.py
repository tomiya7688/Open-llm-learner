#!/usr/bin/env python3
# 定期保存の後の保持計画（plan_retention）の配線の試験。既定では消さず、checkpoint_retention_apply が真の時だけ消すことを確かめる。
# {"責務":{"module":"trainer.apply_checkpoint_retention と設定の検査を確かめる"},
#  "処理":["一時フォルダに 3 つの世代ファイルを作って helper を呼ぶ","既定の設定では消さず emit が 1 回だけ出ることを確かめる","適用の設定が真なら、件数の上限を超えた古い世代だけが消えることを確かめる","最新の世代は、どの設定でも消えないことを確かめる","設定の誤りは InputError になり、bool は整数として受け付けないことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く","外部":"外部へ接続しない"}}
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_retention as cr  # noqa: E402
import trainer  # noqa: E402


# {"責務":{"CheckpointRetentionLoopBase":"一時フォルダに世代ファイルを作り、emit の記録を取る土台"}}
class CheckpointRetentionLoopBase(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作り、後始末を登録する。emit の記録を空にする"}}
        self.dir = tempfile.mkdtemp(prefix="ckpt-loop-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.events = []

    def emit(self, name, data):
        # {"責務":{"emit":"emit の代わりに、名前と中身を記録する"},"引数":{"name":"進捗の名前","data":"中身"}}
        self.events.append((name, data))

    def make(self, step, size=100):
        # {"責務":{"make":"指定の大きさの世代ファイルを作る"},"引数":{"step":"反復数","size":"バイト数"},"戻り値":{"path":"パス"}}
        path = os.path.join(self.dir, cr.generation_name(step))
        with open(path, "wb") as f:
            f.write(b"x" * size)
        return path

    def steps(self):
        # {"責務":{"steps":"残っている世代の反復数"},"戻り値":{"steps":"昇順の一覧"}}
        return [g[0] for g in cr.list_generations(self.dir)]

    def cfg(self, **over):
        # {"責務":{"cfg":"helper に渡す設定を作る（既定は上限なし・削除しない）"},"引数":{"over":"上書きする項目"},"戻り値":{"cfg":"設定の辞書"}}
        base = {"checkpoint_max_count": 0, "checkpoint_max_total_bytes": 0, "checkpoint_retention_apply": False}
        base.update(over)
        return base


# {"責務":{"DefaultNoDeleteTest":"既定の設定では、世代ファイルを一つも消さず、計画を一度だけ報告することを確かめる"}}
class DefaultNoDeleteTest(CheckpointRetentionLoopBase):
    def test_default_config_does_not_delete_and_emits_once(self):
        # {"責務":{"test_default_config_does_not_delete_and_emits_once":"既定の設定で、3 件が残り、emit が 1 回・applied が偽であることを確かめる"}}
        for step in (1, 2, 3):
            self.make(step)
        trainer.apply_checkpoint_retention(self.dir, self.cfg(checkpoint_max_count=2), self.emit)
        self.assertEqual(self.steps(), [1, 2, 3])
        self.assertEqual(len(self.events), 1)
        name, data = self.events[0]
        self.assertEqual(name, "checkpoint_retention")
        self.assertFalse(data["applied"])
        self.assertEqual(data["delete"], 1)  # 計画上は 1 件を消す対象として報告する
        self.assertEqual(data["keep"], 2)

    def test_default_config_with_no_limits_keeps_everything(self):
        # {"責務":{"test_default_config_with_no_limits_keeps_everything":"上限が 0（無制限）なら、計画の削除対象は無く、何も消さないことを確かめる"}}
        for step in (1, 2, 3):
            self.make(step)
        trainer.apply_checkpoint_retention(self.dir, self.cfg(), self.emit)
        self.assertEqual(self.steps(), [1, 2, 3])
        self.assertEqual(self.events[0][1]["delete"], 0)
        self.assertEqual(self.events[0][1]["keep"], 3)


# {"責務":{"ApplyDeleteTest":"適用の設定が真の時だけ消し、消すのは古い世代に限り、最新は必ず残すことを確かめる"}}
class ApplyDeleteTest(CheckpointRetentionLoopBase):
    def test_apply_with_max_count_removes_exactly_oldest(self):
        # {"責務":{"test_apply_with_max_count_removes_exactly_oldest":"件数の上限 2 で、最も古い 1 件だけが消え、新しい 2 件が残ることを確かめる"}}
        for step in (1, 2, 3):
            self.make(step)
        trainer.apply_checkpoint_retention(
            self.dir, self.cfg(checkpoint_max_count=2, checkpoint_retention_apply=True), self.emit)
        self.assertEqual(self.steps(), [2, 3])
        self.assertTrue(self.events[0][1]["applied"])

    def test_newest_is_never_removed(self):
        # {"責務":{"test_newest_is_never_removed":"合計容量の上限が極小でも、今保存した最新の世代は残ることを確かめる"}}
        for step in (1, 2, 3):
            self.make(step)
        trainer.apply_checkpoint_retention(
            self.dir, self.cfg(checkpoint_max_total_bytes=1, checkpoint_retention_apply=True), self.emit)
        self.assertEqual(self.steps(), [3])

    def test_unrelated_files_are_untouched(self):
        # {"責務":{"test_unrelated_files_are_untouched":"世代の名前に合わないファイルは消えないことを確かめる"}}
        for step in (1, 2, 3):
            self.make(step)
        other = os.path.join(self.dir, "notes.txt")
        with open(other, "w", encoding="utf-8") as f:
            f.write("残す")
        trainer.apply_checkpoint_retention(
            self.dir, self.cfg(checkpoint_max_count=1, checkpoint_retention_apply=True), self.emit)
        self.assertTrue(os.path.exists(other))
        self.assertEqual(self.steps(), [3])

    def test_remove_failure_warns_and_does_not_raise(self):
        # {"責務":{"test_remove_failure_warns_and_does_not_raise":"消せない時は例外にせず checkpoint_warning を出すことを確かめる"}}
        for step in (1, 2, 3):
            self.make(step)
        with mock.patch.object(trainer.os, "remove", side_effect=OSError("denied")):
            trainer.apply_checkpoint_retention(
                self.dir, self.cfg(checkpoint_max_count=2, checkpoint_retention_apply=True), self.emit)
        names = [name for name, _ in self.events]
        self.assertIn("checkpoint_warning", names)
        self.assertEqual(self.steps(), [1, 2, 3])


# {"責務":{"ValidationTest":"設定の検査（settings）が新しいキーの誤りを InputError にすることを確かめる"}}
class ValidationTest(unittest.TestCase):
    def test_defaults_are_accepted(self):
        # {"責務":{"test_defaults_are_accepted":"既定の値（0・0・偽）は通ることを確かめる"}}
        cfg = trainer.settings({})
        self.assertEqual(cfg["checkpoint_max_count"], 0)
        self.assertEqual(cfg["checkpoint_max_total_bytes"], 0)
        self.assertIs(cfg["checkpoint_retention_apply"], False)

    def test_bad_values_are_rejected(self):
        # {"責務":{"test_bad_values_are_rejected":"負の数・bool・非整数・非 bool の適用設定が InputError になることを確かめる"}}
        bad = [
            {"checkpoint_max_count": -1},
            {"checkpoint_max_count": True},
            {"checkpoint_max_count": 1.5},
            {"checkpoint_max_total_bytes": -5},
            {"checkpoint_max_total_bytes": False},
            {"checkpoint_retention_apply": "yes"},
            {"checkpoint_retention_apply": 1},
        ]
        for req in bad:
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    trainer.settings(req)

    def test_valid_values_are_accepted(self):
        # {"責務":{"test_valid_values_are_accepted":"0 以上の整数と真偽値の適用設定が通ることを確かめる"}}
        cfg = trainer.settings({"checkpoint_max_count": 2, "checkpoint_max_total_bytes": 1000,
                                "checkpoint_retention_apply": True})
        self.assertEqual(cfg["checkpoint_max_count"], 2)
        self.assertEqual(cfg["checkpoint_max_total_bytes"], 1000)
        self.assertIs(cfg["checkpoint_retention_apply"], True)


if __name__ == "__main__":
    unittest.main()
