# 学習の精度の設定（fp32 と bf16 の自動混合精度）の試験（U268）。bf16 でも損失が有限で学習でき、不正な値は入力の誤りになることを確かめる。
# {"責務":{"module":"precision の受け付け・bf16 の学習が有限に進むこと・不正値の拒否"}}
import math
import os
import tempfile
import unittest

import trainer


class PrecisionTest(unittest.TestCase):
    # {"責務":{"test_bf16_training_stays_finite":"bf16 の学習が終わり、保存された損失が有限になる（U268）"}}
    def test_bf16_training_stays_finite(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabcabc\n" * 40)
            res = trainer.OPS["train"]({"dataset": data, "out_dir": os.path.join(tmp, "m"),
                                        "arch": "transformer", "d_model": 32, "n_layer": 1,
                                        "n_head": 2, "context": 16, "steps": 20, "batch_size": 4,
                                        "log_every": 10, "device": "cpu", "precision": "bf16"})
            self.assertTrue(math.isfinite(res["final_train_loss"]))

    # {"責務":{"test_unknown_precision_is_refused":"fp32・bf16 以外の精度は入力の誤りになる（U268）"}}
    def test_unknown_precision_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abc\n" * 10)
            with self.assertRaises(trainer.InputError):
                trainer.OPS["train"]({"dataset": data, "out_dir": os.path.join(tmp, "m"),
                                      "steps": 2, "device": "cpu", "precision": "fp16"})


if __name__ == "__main__":
    unittest.main()
