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
