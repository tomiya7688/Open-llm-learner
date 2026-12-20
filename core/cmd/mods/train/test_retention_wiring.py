#!/usr/bin/env python3
# 保存後の plan_retention の配線の試験（W01）。保存のあとに、plan_retention が選んだ世代が実際に消えることを確かめる。
# {"責務":{"module":"trainer.apply_retention_plan と save_periodic_checkpoint の配線を確かめる"},
#  "処理":["一時フォルダに世代ファイルを作って上限を当てる","省略時は何もしないことを確かめる","保存の関数を通して、保存後に削除が起きることを確かめる","保存先の外・世代でないファイルは消えないことを確かめる"],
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


# {"責務":{"RetentionWiringBase":"一時フォルダに世代ファイルを作る土台"}}
class RetentionWiringBase(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作り、後始末を登録する"}}
        self.dir = tempfile.mkdtemp(prefix="retention-wiring-")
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


# {"責務":{"ApplyRetentionPlanTest":"apply_retention_plan が plan_retention の delete どおりに世代を消すことを確かめる"}}
class ApplyRetentionPlanTest(RetentionWiringBase):
    def test_unset_does_nothing(self):
        # {"責務":{"test_unset_does_nothing":"上限が両方省略なら、何も消さない"}}
        for s in range(1, 5):
            self.make(s)
        self.assertEqual(trainer.apply_retention_plan(self.dir, {"retention_max_count": None,
                                                                 "retention_max_bytes": None}), [])
        self.assertEqual(self.steps(), [1, 2, 3, 4])

    def test_count_limit_deletes_oldest(self):
        # {"責務":{"test_count_limit_deletes_oldest":"件数の上限で、新しい順に残し、古いものから消える"}}
        for s in range(1, 6):
            self.make(s)
        deleted = trainer.apply_retention_plan(self.dir, {"retention_max_count": 2, "retention_max_bytes": None})
        self.assertEqual(self.steps(), [4, 5])
        self.assertEqual(sorted(deleted), [cr.generation_name(s) for s in (1, 2, 3)])

    def test_bytes_limit_keeps_newest_even_if_over(self):
        # {"責務":{"test_bytes_limit_keeps_newest_even_if_over":"容量の上限を超えても最新 1 件は残る"}}
        for s in range(1, 4):
            self.make(s, 100)
        trainer.apply_retention_plan(self.dir, {"retention_max_count": None, "retention_max_bytes": 50})
        self.assertEqual(self.steps(), [3])

    def test_other_files_and_outside_are_kept(self):
        # {"責務":{"test_other_files_and_outside_are_kept":"世代でないファイルと保存先の外のファイルは消えない"}}
        for s in range(1, 4):
            self.make(s)
        (Path(self.dir) / "notes.txt").write_text("keep")
        outside_dir = tempfile.mkdtemp(prefix="retention-outside-")
        self.addCleanup(shutil.rmtree, outside_dir, True)
        outside = Path(outside_dir, cr.generation_name(0))
        outside.write_bytes(b"x")
        trainer.apply_retention_plan(self.dir, {"retention_max_count": 1, "retention_max_bytes": None})
        self.assertEqual(self.steps(), [3])
        self.assertTrue((Path(self.dir) / "notes.txt").exists())
        self.assertTrue(outside.exists())


# {"責務":{"SavePeriodicWiringTest":"定期保存の関数を通すと、保存後に plan_retention の削除が起きることを確かめる"}}
class SavePeriodicWiringTest(RetentionWiringBase):
    def cfg(self, **extra):
        # {"責務":{"cfg":"定期保存に必要な最小の設定を作る"},"引数":{"extra":"上書きする設定"},"戻り値":{"cfg":"設定の辞書"}}
        base = {"checkpoint_keep_best": False, "checkpoint_min_free_bytes": 0,
                "checkpoint_keep_last": 100, "checkpoint_max_bytes": 0,
                "retention_max_count": None, "retention_max_bytes": None,
                "plan_keep_max_count": None, "plan_keep_max_bytes": None,
                "cap_max_count": 0, "cap_max_bytes": 0}
        base.update(extra)
        return base

    def save(self, cfg, step):
        # {"責務":{"save":"save_periodic_checkpoint を、外部へ接続せず一時フォルダの中だけで呼ぶ"},"引数":{"cfg":"設定","step":"反復数"},"戻り値":{"saved":"保存の結果"},"副作用":{"ファイル":"世代ファイルと最新の保存を書く"}}
        ckpt = os.path.join(self.dir, "checkpoint.pt")

        def fake_save(path, *args, **kwargs):
            # 実際のモデルを使わず、世代ファイルとして印の入ったファイルを書く
            with open(path, "wb") as f:
                f.write(b"x" * 100)

        def fake_link(src, dst):
            # 最新の保存は世代ファイルと同じ中身にする（試験用）
            shutil.copyfile(src, dst)

        with mock.patch.object(trainer, "save_checkpoint", side_effect=fake_save), \
                mock.patch.object(trainer.checkpoint_retention, "link_or_copy", side_effect=fake_link), \
                mock.patch.object(trainer, "emit"):
            return trainer.save_periodic_checkpoint(self.dir, ckpt, cfg, {}, [], None, None, step,
                                                    [], None, None, None)

    def test_save_deletes_by_plan_retention(self):
        # {"責務":{"test_save_deletes_by_plan_retention":"保存を重ねると、件数の上限で古い世代が消える"}}
        cfg = self.cfg(retention_max_count=2)
        for step in (1, 2, 3, 4):
            self.save(cfg, step)
        self.assertEqual(self.steps(), [3, 4])

    def test_save_without_limit_keeps_all(self):
        # {"責務":{"test_save_without_limit_keeps_all":"上限が省略なら、保存後も世代を消さない（既存の挙動）"}}
        cfg = self.cfg()
        for step in (1, 2, 3):
            self.save(cfg, step)
        self.assertEqual(self.steps(), [1, 2, 3])


# {"責務":{"RetentionSettingsTest":"retention_max_count と retention_max_bytes の既定と検査を確かめる"}}
class RetentionSettingsTest(unittest.TestCase):
    def test_defaults_are_unset(self):
        # {"責務":{"test_defaults_are_unset":"既定は省略（None）で、既存の挙動を変えない"}}
        self.assertIsNone(trainer.DEFAULTS["retention_max_count"])
        self.assertIsNone(trainer.DEFAULTS["retention_max_bytes"])

    def test_invalid_values_are_rejected(self):
        # {"責務":{"test_invalid_values_are_rejected":"0 以下・bool・非整数は設定の検査で弾く"}}
        for key in ("retention_max_count", "retention_max_bytes"):
            for bad in (0, -1, True, 1.5, "3"):
                with self.subTest(key=key, value=bad):
                    with self.assertRaises(Exception):
                        trainer._check_gate_keys({key: bad})
            # 省略（None）と 1 以上は通る
            trainer._check_gate_keys({key: None})
            trainer._check_gate_keys({key: 1})


if __name__ == "__main__":
    unittest.main()
