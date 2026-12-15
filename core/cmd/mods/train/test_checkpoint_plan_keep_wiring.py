#!/usr/bin/env python3
# チェックポイントの上限の試験（U3806）。削除が保存先の中の世代ファイルだけに及ぶことを確かめる。
# {"責務":{"CheckpointPlanKeepWiringTest":"trainer.apply_plan_keep が上限を守り、保存先の外や他のファイルを消さないことを確かめる"},
#  "処理":["上限なしは何もしない","件数の上限で古い世代だけ消す","世代でないファイルと保存先の外のファイルは残る","削除の記録が削除より先に出る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く・消す"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_retention  # noqa: E402
import trainer  # noqa: E402


class CheckpointPlanKeepWiringTest(unittest.TestCase):
    # {"責務":{"CheckpointPlanKeepWiringTest":"plan_keep の配線の試験"},"処理":["各試験を一時フォルダで行う"],"引数":[],"戻り値":[],"副作用":{}}

    def _setup(self, root):
        out = Path(root, "ckpt")
        out.mkdir()
        for step in (1, 2, 3, 4):
            (out / checkpoint_retention.generation_name(step)).write_bytes(b"x" * 10)
        (out / "notes.txt").write_text("keep me")
        outside = Path(root, checkpoint_retention.generation_name(0))  # 保存先の外の同名規則のファイル
        outside.write_bytes(b"x")
        return out, outside

    def test_unset_does_nothing(self):
        with tempfile.TemporaryDirectory() as root:
            out, _ = self._setup(root)
            self.assertEqual(trainer.apply_plan_keep(str(out), {}), [])
            self.assertEqual(len(checkpoint_retention.list_generations(str(out))), 4)

    def test_count_limit_deletes_only_old_generations_in_dir(self):
        with tempfile.TemporaryDirectory() as root:
            out, outside = self._setup(root)
            events = []
            orig = trainer.emit
            trainer.emit = lambda name, data: events.append((name, list(data["delete"]), len(checkpoint_retention.list_generations(str(out)))))
            try:
                deleted = trainer.apply_plan_keep(str(out), {"plan_keep_max_count": 2})
            finally:
                trainer.emit = orig
            self.assertEqual(deleted, [checkpoint_retention.generation_name(1), checkpoint_retention.generation_name(2)])
            self.assertEqual([s for s, *_ in checkpoint_retention.list_generations(str(out))], [3, 4])
            self.assertTrue((out / "notes.txt").exists())
            self.assertTrue(outside.exists())
            # 記録は削除の前（その時点では 4 件）に出ている
            self.assertEqual(events[0][0], "checkpoint_plan_keep")
            self.assertEqual(events[0][2], 4)

    def test_bytes_limit(self):
        with tempfile.TemporaryDirectory() as root:
            out, _ = self._setup(root)
            trainer.apply_plan_keep(str(out), {"plan_keep_max_bytes": 25})
            self.assertEqual([s for s, *_ in checkpoint_retention.list_generations(str(out))], [3, 4])

    def test_invalid_limit_rejected(self):
        for v in (0, -1, True, "3"):
            with self.assertRaises(trainer.InputError):
                trainer._check_gate_keys({"plan_keep_max_count": v})


if __name__ == "__main__":
    unittest.main()
