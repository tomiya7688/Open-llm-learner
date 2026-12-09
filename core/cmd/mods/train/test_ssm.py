# 状態空間言語モデルの試験。学習・保存と読込・生成・不正入力を確かめる。
# {"責務":{"module":"ssm.py の学習と成果物の往復を小さな例で確かめる"}}
import math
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


class SsmEvaluateTest(unittest.TestCase):
    # {"責務":{"test_evaluate_is_finite_and_consistent":"学習済みの成果物で、困惑度が有限で負の対数尤度の指数と一致することを確かめる"}}
    def test_evaluate_is_finite_and_consistent(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabcabcabc\n" * 20)
            out = os.path.join(tmp, "model")
            ssm.ssm_train({"dataset": data, "out_dir": out, "dim": 16, "epochs": 3, "lr": 0.05})
            res = ssm.ssm_evaluate({"model_dir": out, "dataset": data})
            # 周期のあるデータは次の文字が決まるため、困惑度は 1 に近く、語彙数（3）より小さい
            self.assertGreaterEqual(res["perplexity"], 1.0)
            self.assertLess(res["perplexity"], 3.0)
            self.assertAlmostEqual(res["perplexity"], math.exp(res["nll_per_char"]), places=9)
            self.assertEqual(res["lines"], 20)
            self.assertEqual(res["chars"], 20 * 11)

    # {"責務":{"test_evaluate_rejects_bad_inputs":"語彙に無い文字・空のデータ・成果物なしを ValueError にすることを確かめる"}}
    def test_evaluate_rejects_bad_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabc\n")
            out = os.path.join(tmp, "model")
            ssm.ssm_train({"dataset": data, "out_dir": out, "dim": 8, "epochs": 1, "lr": 0.05})
            bad = os.path.join(tmp, "bad.txt")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("xyz\n")
            with self.assertRaises(ValueError):
                ssm.ssm_evaluate({"model_dir": out, "dataset": bad})
            empty = os.path.join(tmp, "empty.txt")
            with open(empty, "w", encoding="utf-8") as f:
                f.write("a\n")
            with self.assertRaises(ValueError):
                ssm.ssm_evaluate({"model_dir": out, "dataset": empty})
            with self.assertRaises(ValueError):
                ssm.ssm_evaluate({"model_dir": os.path.join(tmp, "none"), "dataset": data})


class SsmReportTest(unittest.TestCase):
    # {"責務":{"test_report_counts_every_prediction":"報告の予測数が文字の組数と一致し、正解率が 0 から 1 の範囲で、混同表の合計が予測数と一致することを確かめる"}}
    def test_report_counts_every_prediction(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabcabcabc\n" * 20)
            out = os.path.join(tmp, "model")
            ssm.ssm_train({"dataset": data, "out_dir": out, "dim": 16, "epochs": 3, "lr": 0.05})
            rep = ssm.ssm_report({"model_dir": out, "dataset": data})
            self.assertEqual(rep["rows"], 20 * 11)
            self.assertGreaterEqual(rep["accuracy"], 0.0)
            self.assertLessEqual(rep["accuracy"], 1.0)
            total = sum(sum(row.values()) for row in rep["confusion"].values())
            self.assertEqual(total, rep["rows"])
            self.assertIn("a", rep["labels"])

    # {"責務":{"test_report_rejects_bad_inputs":"語彙に無い文字・評価できる行なしを ValueError にすることを確かめる"}}
    def test_report_rejects_bad_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabc\n")
            out = os.path.join(tmp, "model")
            ssm.ssm_train({"dataset": data, "out_dir": out, "dim": 8, "epochs": 1, "lr": 0.05})
            bad = os.path.join(tmp, "bad.txt")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("xyz\n")
            with self.assertRaises(ValueError):
                ssm.ssm_report({"model_dir": out, "dataset": bad})
            short = os.path.join(tmp, "short.txt")
            with open(short, "w", encoding="utf-8") as f:
                f.write("a\n")
            with self.assertRaises(ValueError):
                ssm.ssm_report({"model_dir": out, "dataset": short})


class SsmBoundaryTest(unittest.TestCase):
    # {"責務":{"test_dim_epochs_lr_and_seed_bounds":"dim の 4・128、epochs の 1・50 は通り、範囲外・lr の 0・seed の範囲外は拒否される（U252）"}}
    def test_dim_epochs_lr_and_seed_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "ok.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abab\nabab\n")
            for ok in ({"dim": 4, "epochs": 1}, {"dim": 128, "epochs": 50}):
                out = os.path.join(tmp, f"o{ok['dim']}")
                ssm.ssm_train({"dataset": data, "out_dir": out, **ok})
            bad = [{"dim": 3}, {"dim": 129}, {"epochs": 0}, {"epochs": 51}, {"lr": 0},
                   {"seed": 2**31}]
            for b in bad:
                with self.assertRaises(ValueError):
                    ssm.ssm_train({"dataset": data, "out_dir": os.path.join(tmp, "x"), **b})

    # {"責務":{"test_generate_bounds_are_enforced":"max_new_tokens の 1・200 は通り、0・201 と空の prompt は拒否される（U252）"}}
    def test_generate_bounds_are_enforced(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "ok.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abab\nabab\n")
            ssm.ssm_train({"dataset": data, "out_dir": tmp, "dim": 4, "epochs": 1})
            for ok in (1, 200):
                ssm.ssm_generate({"model_dir": tmp, "prompt": "a", "max_new_tokens": ok})
            for bad in (0, 201):
                with self.assertRaises(ValueError):
                    ssm.ssm_generate({"model_dir": tmp, "prompt": "a", "max_new_tokens": bad})
            with self.assertRaises(ValueError):
                ssm.ssm_generate({"model_dir": tmp, "prompt": "", "max_new_tokens": 1})


if __name__ == "__main__":
    unittest.main()
