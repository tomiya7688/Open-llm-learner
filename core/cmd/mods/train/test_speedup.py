# 推論の高速化（speedup）の試験（U271）。int8 の動的量子化が元のモデルの近くの出力を出すこと、
# 速さの計測（inference_speed）の結果の形、入力の誤りの拒否を確かめる。
# {"責務":{"module":"int8 の量子化の出力、inference_speed の結果の形、不正な入力の拒否"}}
import os
import tempfile
import unittest

import torch

import speedup
import trainer


class SpeedupTest(unittest.TestCase):
    # {"責務":{"setUp":"小さな成果物を学習して、試験の入力にする"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(self.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabcabd\n" * 300)
        self.model_dir = os.path.join(self.tmp.name, "m")
        trainer.OPS["train"]({"dataset": data, "out_dir": self.model_dir, "arch": "transformer",
                              "d_model": 32, "n_layer": 2, "n_head": 4, "context": 32, "steps": 5,
                              "batch_size": 4, "log_every": 5, "device": "cpu"})

    # {"責務":{"tearDown":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"test_int8_output_is_close_to_the_original":"int8 の出力のずれが小さく、元のモデルと同じ形の出力を返す（U271）"}}
    def test_int8_output_is_close_to_the_original(self):
        model, _, _ = trainer.load_model(self.model_dir, torch.device("cpu"))
        q = speedup.quantize_int8(model)
        ids = torch.randint(0, 256, (1, 16))
        with torch.no_grad():
            a, b = model(ids), q(ids)
        self.assertEqual(a.shape, b.shape)
        self.assertTrue(torch.isfinite(b).all())
        self.assertLess((a - b).abs().max().item(), 1.0)

    # {"責務":{"test_inference_speed_reports_the_timings":"inference_speed が時間と一致の割合を返し、キャッシュと再計算の出力が同じになる（U271）"}}
    def test_inference_speed_reports_the_timings(self):
        res = trainer.OPS["inference_speed"]({"model_dir": self.model_dir, "prompt_len": 8, "new_tokens": 12})
        for key in ("recompute_sec", "cache_sec", "int8_cache_sec"):
            self.assertGreaterEqual(res[key], 0)
        self.assertGreaterEqual(res["top1_agreement"], 0)
        self.assertLessEqual(res["top1_agreement"], 1)
        self.assertTrue(res["same_as_recompute"])

    # {"責務":{"test_bad_speed_inputs_are_refused":"文脈を超える長さ・0 以下・成果物の無い入力は入力の誤りになる（U271）"}}
    def test_bad_speed_inputs_are_refused(self):
        with self.assertRaises(trainer.InputError):
            trainer.OPS["inference_speed"]({"model_dir": self.model_dir, "prompt_len": 30, "new_tokens": 10})
        with self.assertRaises(trainer.InputError):
            trainer.OPS["inference_speed"]({"model_dir": self.model_dir, "prompt_len": 0})
        with self.assertRaises(trainer.InputError):
            trainer.OPS["inference_speed"]({"model_dir": os.path.join(self.tmp.name, "none")})


if __name__ == "__main__":
    unittest.main()
