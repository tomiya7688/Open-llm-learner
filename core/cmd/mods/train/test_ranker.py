# 線形の順位付け（ranker_train・ranker_rank・ranker_evaluate）の試験。学習で語の一致が上位に来ること、入力の誤りの拒否を確かめる。
# {"責務":{"module":"学習・順位・評価の動きと、データや要求の誤りの拒否を確かめる"},
#  "処理":["問いと正解・不正解の候補の組を作って学習する","正解の候補が上位に来るか確かめる","評価の正解率を確かめる","誤った入力を拒否するか確かめる"]}
import os
import tempfile
import unittest

import ranker

PAIRS = [
    "猫の餌 は何\t天気予報\t0",
    "猫の餌 は何\t猫の餌の種類\t1",
    "犬の散歩 コース\t犬の散歩道\t1",
    "犬の散歩 コース\t株価\t0",
    "株価 の 推移\t株価の推移表\t1",
    "株価 の 推移\t猫の餌\t0",
]


def _data(lines):
    d = tempfile.mkdtemp()
    path = os.path.join(d, "pairs.tsv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return d, path


class RankerTest(unittest.TestCase):
    def _train(self):
        d, path = _data(PAIRS)
        out = os.path.join(d, "model")
        ranker.ranker_train({"dataset": path, "out_dir": out, "epochs": 30, "lr": 0.5})
        return out, path

    def test_related_candidate_ranks_first(self):
        out, _ = self._train()
        res = ranker.ranker_rank({"model_dir": out, "query": "猫の餌 は何",
                                  "candidates": ["天気予報", "猫の餌の種類", "株価"]})
        self.assertEqual(res["ranked"][0]["text"], "猫の餌の種類")

    def test_evaluate_reports_top1_accuracy(self):
        out, path = self._train()
        res = ranker.ranker_evaluate({"model_dir": out, "dataset": path})
        self.assertEqual(res["queries"], 3)
        self.assertGreaterEqual(res["top1_accuracy"], 0.75)

    def test_training_is_reproducible(self):
        d, path = _data(PAIRS)
        a = os.path.join(d, "a")
        b = os.path.join(d, "b")
        ranker.ranker_train({"dataset": path, "out_dir": a, "epochs": 3, "seed": 7})
        ranker.ranker_train({"dataset": path, "out_dir": b, "epochs": 3, "seed": 7})
        self.assertEqual(open(os.path.join(a, "ranker.json")).read(), open(os.path.join(b, "ranker.json")).read())

    def test_bad_data_is_refused(self):
        d = tempfile.mkdtemp()
        for lines in [["a\tb"], ["a\tb\t2"], ["\tb\t1"], [""]]:
            _, path = _data(lines)
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                ranker.ranker_train({"dataset": path, "out_dir": os.path.join(d, "m")})

    def test_bad_requests_are_refused(self):
        out, _ = self._train()
        bad = [
            {"query": "", "candidates": ["a"]},
            {"query": "a", "candidates": []},
            {"query": "a", "candidates": [""]},
            {"query": "a", "candidates": ["x"] * 51},
        ]
        for req in bad:
            with self.subTest(req=req), self.assertRaises(ValueError):
                ranker.ranker_rank(dict(req, model_dir=out))

    def test_train_refuses_bad_parameters(self):
        _, path = _data(PAIRS)
        for extra in [{"epochs": 0}, {"lr": 2}, {"seed": "x"}]:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                ranker.ranker_train(dict(extra, dataset=path, out_dir=tempfile.mkdtemp()))


if __name__ == "__main__":
    unittest.main()
