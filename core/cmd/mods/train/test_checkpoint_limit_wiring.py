#!/usr/bin/env python3
# チェックポイントの件数と容量の上限を学習の定期保存に配線した時の試験（U3303）。
# select_checkpoints で削る保存の順番、最良と最新の保持、省略時の既定、明示された値の検査、削除の失敗で学習を止めないことを確かめる。
# {"責務":{"module":"trainer.apply_checkpoint_limit と設定の検査（keep_checkpoints・checkpoint_max_bytes）を確かめる"},
#  "処理":["一時フォルダに世代ファイルを作って上限を当てる","上限の値の検査を settings で確かめる","小さな学習で定期保存に配線されていることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_retention as cr  # noqa: E402

try:
    import torch  # noqa: F401
    import trainer
    HAVE_TORCH = True
except ImportError:
    HAVE_TORCH = False


# {"責務":{"LimitBase":"一時フォルダに世代ファイルを作る土台"}}
class LimitBase(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"}}
        self.dir = tempfile.mkdtemp(prefix="ckpt-limit-")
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


# {"責務":{"ApplyLimitTest":"apply_checkpoint_limit が select_checkpoints の結果どおりに世代を消すことを確かめる"}}
@unittest.skipUnless(HAVE_TORCH, "PyTorch が必要")
class ApplyLimitTest(LimitBase):
    def losses(self):
        # {"責務":{"losses":"試験用の損失の辞書（step 2 が最良）"},"戻り値":{"losses":"反復数から損失への辞書"}}
        return {1: 5.0, 2: 1.0, 3: 4.0, 4: 3.0, 5: 3.5, 6: 3.8}

    def test_keep_count_drops_oldest_except_best(self):
        # {"責務":{"test_keep_count_drops_oldest_except_best":"個数の上限で、最良と新しい順の残りを残し、古い順に消える"}}
        for s in range(1, 7):
            self.make(s)
        warnings = trainer.apply_checkpoint_limit(self.dir, {"keep_checkpoints": 3, "checkpoint_max_bytes": 0},
                                                  self.losses(), True)
        # 最良 2 を残し、新しい順に 6・5 を残す。残りの 1・3・4 が消える
        self.assertEqual(self.steps(), [2, 5, 6])
        self.assertEqual(warnings, [])

    def test_max_bytes_drops_until_fit(self):
        # {"責務":{"test_max_bytes_drops_until_fit":"合計容量の上限を超える分を、新しい順に詰めて残りを消す"}}
        for s in range(1, 6):
            self.make(s, 100)
        trainer.apply_checkpoint_limit(self.dir, {"keep_checkpoints": None, "checkpoint_max_bytes": 250},
                                       {}, False)
        self.assertEqual(self.steps(), [4, 5])

    def test_best_kept_even_if_over_bytes(self):
        # {"責務":{"test_best_kept_even_if_over_bytes":"最良は容量の上限を超えても残り、最新も残る"}}
        for s in range(1, 5):
            self.make(s, 100)
        losses = {1: 3.0, 2: 1.0, 3: 2.0, 4: 2.5}
        trainer.apply_checkpoint_limit(self.dir, {"keep_checkpoints": None, "checkpoint_max_bytes": 100},
                                       losses, True)
        self.assertEqual(self.steps(), [2, 4])

    def test_no_best_flag_when_keep_best_off(self):
        # {"責務":{"test_no_best_flag_when_keep_best_off":"keep_best が偽なら最良を特別扱いせず、新しい順で残す"}}
        for s in range(1, 5):
            self.make(s)
        trainer.apply_checkpoint_limit(self.dir, {"keep_checkpoints": 2}, self.losses(), False)
        # 最良の印が無いので、新しい順の 4・3 だけが残る（最良の 2 は特別扱いされない）
        self.assertEqual(self.steps(), [3, 4])

    def test_omitted_limits_delete_nothing(self):
        # {"責務":{"test_omitted_limits_delete_nothing":"上限が省略（None と 0）なら何も消さない"}}
        for s in range(1, 4):
            self.make(s)
        warnings = trainer.apply_checkpoint_limit(self.dir, {"keep_checkpoints": None, "checkpoint_max_bytes": 0},
                                                  {}, True)
        self.assertEqual(self.steps(), [1, 2, 3])
        self.assertEqual(warnings, [])

    def test_remove_failure_is_warning(self):
        # {"責務":{"test_remove_failure_is_warning":"消せない世代は警告にして、残りは消して学習を続ける"}}
        for s in range(1, 5):
            self.make(s)
        real_remove = os.remove

        def flaky(path):
            # {"責務":{"flaky":"世代 1 の削除だけ失敗させる"},"引数":{"path":"消すパス"}}
            if path.endswith(cr.generation_name(1)):
                raise OSError("denied")
            real_remove(path)

        with mock.patch.object(trainer.os, "remove", side_effect=flaky):
            warnings = trainer.apply_checkpoint_limit(self.dir, {"keep_checkpoints": 2}, {}, False)
        self.assertTrue(any("消せませんでした" in w for w in warnings))
        self.assertIn(1, self.steps())
        self.assertNotIn(2, self.steps())


# {"責務":{"LimitSettingsTest":"keep_checkpoints と checkpoint_max_bytes の検査を確かめる"}}
@unittest.skipUnless(HAVE_TORCH, "PyTorch が必要")
class LimitSettingsTest(unittest.TestCase):
    def cfg(self, **kw):
        # {"責務":{"cfg":"検査を通る最小の入力に上書きを足して settings に渡す"},"引数":{"kw":"上書き"},"戻り値":{"cfg":"検査済みの設定"}}
        return trainer.settings(dict(kw))

    def test_omitted_is_none_and_zero(self):
        # {"責務":{"test_omitted_is_none_and_zero":"省略の既定は keep_checkpoints が None、checkpoint_max_bytes は従来の 0"}}
        c = self.cfg()
        self.assertIsNone(c["keep_checkpoints"])
        self.assertEqual(c["checkpoint_max_bytes"], 0)
        self.assertIsNone(self.cfg(keep_checkpoints=None)["keep_checkpoints"])

    def test_explicit_valid_values(self):
        # {"責務":{"test_explicit_valid_values":"1 以上の整数は通り、そのまま cfg に入る"}}
        c = self.cfg(keep_checkpoints=2, checkpoint_max_bytes=4096)
        self.assertEqual((c["keep_checkpoints"], c["checkpoint_max_bytes"]), (2, 4096))

    def test_rejections(self):
        # {"責務":{"test_rejections":"0 以下・bool・整数でない値を、両方の上限で拒否する"}}
        bad = [0, -1, True, False, 1.5, "3"]
        for key in ("keep_checkpoints", "checkpoint_max_bytes"):
            for value in bad:
                with self.subTest(key=key, value=value):
                    with self.assertRaises(trainer.InputError):
                        self.cfg(**{key: value})


# {"責務":{"LimitTrainTest":"小さな学習で、定期保存に上限が配線されていることを確かめる"}}
@unittest.skipUnless(HAVE_TORCH, "PyTorch が必要")
class LimitTrainTest(LimitBase):
    def test_keep_checkpoints_in_training(self):
        # {"責務":{"test_keep_checkpoints_in_training":"学習の最後に残る世代が keep_checkpoints 個以下で、最新が残る"}}
        data = os.path.join(self.dir, "data.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcdefghij" * 300)
        out = os.path.join(self.dir, "out")
        s = {"steps": 12, "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16, "batch_size": 4,
             "log_every": 1, "checkpoint_every": 2, "device": "cpu", "keep_checkpoints": 2,
             "checkpoint_keep_best": False}
        res = trainer.train({"dataset": data, "out_dir": out, "skip_hardware_check": True, **s})
        self.assertEqual(res["steps"], 12)
        self.assertEqual([g[0] for g in cr.list_generations(out)], [8, 10])
        self.assertTrue(os.path.exists(os.path.join(out, "checkpoint.pt")))


if __name__ == "__main__":
    unittest.main()
