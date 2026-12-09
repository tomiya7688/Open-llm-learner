# N-gram の op（学習・評価・生成）の往復を確かめる。成果物の形式・入力の誤りを含む。
# {"責務":{"module":"ngram_train / ngram_evaluate / ngram_generate と、不正入力の扱いを確かめる"}}
import os
import tempfile
import unittest

import ngram


class NgramOpsTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに学習データを置く"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "data.txt")
        with open(self.data, "wb") as f:
            f.write(b"the cat sat on the mat. " * 50)
        self.out = os.path.join(self.tmp.name, "model")

    # {"責務":{"tearDown":"一時フォルダを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"test_round_trip":"学習・評価・生成の順に動き、成果物が形式どおりに読めることを確かめる"}}
    def test_round_trip(self):
        res = ngram.ngram_train({"dataset": self.data, "out_dir": self.out, "order": 3, "k": 0.1})
        self.assertEqual(res["order"], 3)
        self.assertTrue(os.path.exists(os.path.join(self.out, "ngram.json")))
        ev = ngram.ngram_evaluate({"model_dir": self.out, "dataset": self.data})
        self.assertAlmostEqual(ev["perplexity"], __import__("math").exp(ev["nll"]), places=9)
        gen = ngram.ngram_generate({"model_dir": self.out, "prompt": "the ", "max_new_tokens": 20, "seed": 3})
        again = ngram.ngram_generate({"model_dir": self.out, "prompt": "the ", "max_new_tokens": 20, "seed": 3})
        self.assertEqual(gen, again)
        self.assertEqual(gen["tokens"], 20)

    # {"責務":{"test_invalid_inputs":"order・k・prompt・max_new_tokens・形式の誤りを ValueError にすることを確かめる"}}
    def test_invalid_inputs(self):
        base = {"dataset": self.data, "out_dir": self.out}
        with self.assertRaises(ValueError):
            ngram.ngram_train({**base, "order": 1})
        with self.assertRaises(ValueError):
            ngram.ngram_train({**base, "k": 0})
        ngram.ngram_train({**base, "order": 2})
        with self.assertRaises(ValueError):
            ngram.ngram_generate({"model_dir": self.out, "prompt": 5, "max_new_tokens": 3})
        with self.assertRaises(ValueError):
            ngram.ngram_generate({"model_dir": self.out, "prompt": "a", "max_new_tokens": 0})
        bad = os.path.join(self.out, "ngram.json")
        with open(bad, "w", encoding="utf-8") as f:
            f.write('{"format":"other","format_version":"1"}')
        with self.assertRaises(ValueError):
            ngram.ngram_evaluate({"model_dir": self.out, "dataset": self.data})


if __name__ == "__main__":
    unittest.main()


class NgramReportTest(unittest.TestCase):
    # {"責務":{"test_report_predicts_periodic_bytes":"周期のあるデータで、報告の正解率が高く、混同表の合計が予測数と一致することを確かめる"}}
    def test_report_predicts_periodic_bytes(self):
        import ngram
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abc" * 30)
            out = os.path.join(tmp, "model")
            ngram.ngram_train({"dataset": data, "out_dir": out, "order": 3})
            rep = ngram.ngram_report({"model_dir": out, "dataset": data})
            self.assertGreater(rep["accuracy"], 0.9)
            self.assertEqual(rep["rows"], 90 - 2)
            total = sum(sum(row.values()) for row in rep["confusion"].values())
            self.assertEqual(total, rep["rows"])

    # {"責務":{"test_report_rejects_short_data":"窓の長さ以下のデータを ValueError にすることを確かめる"}}
    def test_report_rejects_short_data(self):
        import ngram
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abc" * 30)
            out = os.path.join(tmp, "model")
            ngram.ngram_train({"dataset": data, "out_dir": out, "order": 3})
            short = os.path.join(tmp, "short.txt")
            with open(short, "w", encoding="utf-8") as f:
                f.write("ab")
            with self.assertRaises(ValueError):
                ngram.ngram_report({"model_dir": out, "dataset": short})
