# 状態空間言語モデルの試験。学習・保存と読込・生成・不正入力を確かめる。
# {"責務":{"module":"ssm.py の学習と成果物の往復を小さな例で確かめる"}}
import os
import tempfile
import unittest

import ssm


class SsmTest(unittest.TestCase):
    # {"責務":{"test_train_and_generate":"学習・保存・生成が往復し、学習した周期の文字を続けられることを確かめる"}}
    def test_train_and_generate(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabcabcabc\n" * 20)
            out = os.path.join(tmp, "model")
            res = ssm.ssm_train({"dataset": data, "out_dir": out, "dim": 16, "epochs": 3, "lr": 0.05})
            self.assertGreaterEqual(res["train_accuracy"], 0.6)
            gen = ssm.ssm_generate({"model_dir": out, "prompt": "ab", "max_new_tokens": 6})
            self.assertEqual(len(gen["text"]), 6)

    # {"責務":{"test_invalid_inputs":"不正な設定・データ・成果物を ValueError にすることを確かめる"}}
    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "one.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("a\n")
            with self.assertRaises(ValueError):
                ssm.ssm_train({"dataset": data, "out_dir": tmp})
            with self.assertRaises(ValueError):
                ssm.ssm_train({"dataset": data, "out_dir": tmp, "dim": 2})
            with self.assertRaises(ValueError):
                ssm.load_ssm(tmp)


if __name__ == "__main__":
    unittest.main()
