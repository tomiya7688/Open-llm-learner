# チェックポイントの件数・容量の上限（checkpoint_cap）を保存処理に組み込んだ時の試験（Z111）。
# 保存を2回以上行い、件数の上限で古いものが消え、上限が 0 以下なら何も消さず、最新の世代は消さないことを確かめる。
# {"責務":{"module":"trainer.save_periodic_checkpoint と trainer.apply_checkpoint_cap の配線を確かめる"}, "処理":["一時フォルダに小さなモデルで定期保存を複数回行う","件数の上限で古い世代だけ消えることを確かめる","上限 0 以下では消さないことを確かめる","容量の上限でも最新を守ることを確かめる"], "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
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

import torch  # noqa: E402


# {"責務":{"SaveCapTest":"定期保存に件数・容量の上限を配線した時の試験"}}
class SaveCapTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダと小さなモデルと最適化器を用意し、出力を抑える"},"処理":["一時フォルダを作って後始末を登録する","線形モデルと SGD を作る","emit を空の関数に置き換える"]}
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ckpt-cap-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.out = os.path.join(self.dir, "ckpt")
        os.makedirs(self.out)
        self.ckpt_path = os.path.join(self.out, "checkpoint.pt")
        torch.manual_seed(0)
        self.model = torch.nn.Linear(2, 2)
        self.opt = torch.optim.SGD(self.model.parameters(), lr=0.1)
        patcher = mock.patch.object(trainer, "emit", lambda *a, **k: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    # {"責務":{"_cfg":"定期保存に必要な設定を作り、上限だけ差し替える"},"引数":{"cap_count":"残す件数の上限","cap_bytes":"残す合計容量の上限"},"戻り値":{"cfg":"設定の dict"}}
    def _cfg(self, cap_count=0, cap_bytes=0):
        return {
            "checkpoint_keep_best": False,
            "checkpoint_min_free_bytes": 0,
            "checkpoint_keep_last": 10,  # 既存の保持で消えないよう大きくする
            "checkpoint_max_bytes": 0,
            "cap_max_count": cap_count,
            "cap_max_bytes": cap_bytes,
        }

    # {"責務":{"_save":"定期保存を1回行う"},"引数":{"cfg":"設定","step":"反復数"},"戻り値":{"saved":"保存したかどうか"}}
    def _save(self, cfg, step):
        return trainer.save_periodic_checkpoint(self.out, self.ckpt_path, cfg, {}, [], self.model, self.opt, step,
                                                [], torch.Generator().manual_seed(step), "sig", None)

    # {"責務":{"_steps":"残っている世代の反復数を昇順で返す"},"戻り値":{"steps":"反復数の一覧"}}
    def _steps(self):
        return sorted(step for step, *_ in cr.list_generations(self.out))

    # {"責務":{"test_count_cap_deletes_oldest_after_saves":"保存を3回行い、件数の上限 2 で最も古い世代だけが消えることを確かめる"},
    #  "処理":["上限 2 で step 1 から 3 まで保存する","残るのが step 2 と 3 だけか確かめる","checkpoint.pt が残ることを確かめる"]}
    def test_count_cap_deletes_oldest_after_saves(self):
        cfg = self._cfg(cap_count=2)
        for step in (1, 2, 3):
            self.assertTrue(self._save(cfg, step))
        self.assertEqual(self._steps(), [2, 3])
        self.assertTrue(os.path.exists(self.ckpt_path))

    # {"責務":{"test_disabled_cap_deletes_nothing":"上限が 0 以下の時は、保存を重ねても何も消さないことを確かめる"},
    #  "処理":["件数と容量の上限を 0 と負の値にして 3 回保存する","3 回とも残ることを確かめる"]}
    def test_disabled_cap_deletes_nothing(self):
        for cfg in (self._cfg(0, 0), self._cfg(-1, -5)):
            for step in (1, 2, 3):
                self._save(cfg, step)
            self.assertEqual(self._steps(), [1, 2, 3])
            for path in cr.list_generations(self.out):
                os.remove(path[1])

    # {"責務":{"test_bytes_cap_keeps_newest_even_when_too_small":"容量の上限が 1 バイトでも最新の世代は消さないことを確かめる"},
    #  "処理":["容量の上限 1 で保存を3回行う","最新の step 3 だけが残ることを確かめる"]}
    def test_bytes_cap_keeps_newest_even_when_too_small(self):
        cfg = self._cfg(cap_bytes=1)
        for step in (1, 2, 3):
            self._save(cfg, step)
        self.assertEqual(self._steps(), [3])


if __name__ == "__main__":
    unittest.main()
