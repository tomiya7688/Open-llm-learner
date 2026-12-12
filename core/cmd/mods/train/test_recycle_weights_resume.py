#!/usr/bin/env python3
# 重み・勾配の退避（U722）とチェックポイントからの再開の組み合わせの試験（U723）。小さな CPU モデルで確かめる。
# {"責務":{"RecycleWeightsResumeTest":"退避ありで通しに走らせた結果と、途中で止めて再開した結果（退避あり）が一致し、再開後も退避が働くことを確かめる"},
#  "処理":["退避ありで 6 反復を通しで走らせる","退避ありで 3 反復の途中保存を残し、そこから 6 反復まで再開して比べる","再開の後の反復でも退避が行われたことを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import trainer  # noqa: E402
import weights_offload  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu", "lr": 0.01, "steps": 6, "lr_schedule": "constant",
        "warmup_steps": 0, "log_every": 1}


class RecycleWeightsResumeTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダ・学習用のテキスト・退避先を作る"},"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "train.txt"
        self.data.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")
        self.sp = self.root / "sp"
        self.sp.mkdir()

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _run(self, out, **extra):
        # {"責務":{"_run":"退避ありの設定を重ねて学習を一度走らせる"},"引数":{"out":"出力先","extra":"追加の設定"},"戻り値":{"result":"学習の結果"}}
        return trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / out),
                              "spill_dir": str(self.sp), "spill_limit_bytes": 1 << 28, "weights_offload": True, **extra})

    def _cut(self):
        # {"責務":{"_cut":"退避ありで 6 反復の学習を走らせ、3 反復の途中保存を checkpoint.pt に残す（保存は最終反復の前だけなので、再開は 3 反復から始まる）"},
        #  "引数":[],"戻り値":{"step":"checkpoint.pt に入っている反復"},"副作用":{"ファイル":"cut の下に checkpoint.pt を書く"}}
        self._run("cut", checkpoint_every=3)
        ckpt = self.root / "cut" / "checkpoint.pt"
        self.assertTrue(ckpt.exists())
        step = torch.load(ckpt, map_location="cpu", weights_only=True)["step"]
        self.assertEqual(step, 3)
        return step

    def test_resume_with_offload_matches_fresh_offload(self):
        # {"責務":{"test_resume_with_offload_matches_fresh_offload":"退避ありで 3 反復の途中保存から再開した結果が、退避ありの通しの結果と一致する"}}
        fresh = self._run("fresh")
        self._cut()
        resumed = self._run("cut", checkpoint_every=0, resume=True)
        self.assertEqual(resumed["steps"], fresh["steps"])
        self.assertAlmostEqual(resumed["valid_loss"], fresh["valid_loss"], places=5)

    def test_resume_with_offload_matches_no_offload(self):
        # {"責務":{"test_resume_with_offload_matches_no_offload":"退避ありの再開の結果が、退避なしの通しの結果とも一致する"}}
        plain = trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "plain")})
        self._cut()
        resumed = self._run("cut", checkpoint_every=0, resume=True)
        self.assertAlmostEqual(resumed["valid_loss"], plain["valid_loss"], places=5)

    def test_offload_keeps_working_after_resume(self):
        # {"責務":{"test_offload_keeps_working_after_resume":"再開の後の反復でも退避が行われる（最後の反復を除く 2 回）"}}
        self._cut()
        seen = []
        orig = weights_offload.WeightsOffloader.offload

        def spy(self):
            n = orig(self)
            seen.append(n)
            return n
        weights_offload.WeightsOffloader.offload = spy
        try:
            self._run("cut", checkpoint_every=0, resume=True)
        finally:
            weights_offload.WeightsOffloader.offload = orig
        self.assertEqual(len(seen), 2)  # 反復 4・5 の後。最後の 6 の後は退避しない
        self.assertTrue(all(n > 0 for n in seen))


if __name__ == "__main__":
    unittest.main()
