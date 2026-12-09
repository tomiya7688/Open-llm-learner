# CRF の試験。前向き・後ろ向きの確率の和、Viterbi の正しさ、学習の往復、不正入力を確かめる。
# {"責務":{"module":"crf.py の確率計算・復号・学習と成果物を小さな例で確かめる"}}
import math
import os
import tempfile
import unittest

import crf


class CrfTest(unittest.TestCase):
    # {"責務":{"test_marginals_sum_to_one":"各位置の周辺確率の和が 1 になり、遷移の周辺確率の和が位置数-1 になることを確かめる"}}
    def test_marginals_sum_to_one(self):
        emit = [[0.1, 0.5], [0.3, -0.2], [0.0, 0.9]]
        trans = [[0.2, -0.1], [0.0, 0.4]]
        _, marg, pair = crf.forward_backward(emit, trans)
        for row in marg:
            self.assertAlmostEqual(sum(row), 1.0, places=9)
        self.assertAlmostEqual(sum(sum(r) for r in pair), 2.0, places=9)

    # {"責務":{"test_viterbi_matches_brute_force":"Viterbi の結果が、全ての列挙の最大と一致することを確かめる"}}
    def test_viterbi_matches_brute_force(self):
        import itertools

        emit = [[0.5, 0.1, -0.3], [0.0, 0.8, 0.2], [0.4, -0.5, 0.9], [0.1, 0.1, 0.1]]
        trans = [[0.1, -0.2, 0.0], [0.3, 0.0, -0.1], [-0.4, 0.2, 0.5]]

        def score(path):
            s = sum(emit[t][c] for t, c in enumerate(path))
            return s + sum(trans[path[t]][path[t + 1]] for t in range(len(path) - 1))

        best = max(itertools.product(range(3), repeat=4), key=score)
        self.assertEqual(crf.viterbi(emit, trans), list(best))

    # {"責務":{"test_training_round_trip":"学習・保存・復号・評価が往復し、学習データの文字を概ね正しく付けられることを確かめる"}}
    def test_training_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.tsv")
            with open(data, "w", encoding="utf-8") as f:
                for _ in range(20):
                    f.write("a\tB\nb\tI\n\n")
                    f.write("c\tO\nd\tO\n\n")
            out = os.path.join(tmp, "model")
            res = crf.crf_train({"dataset": data, "out_dir": out, "epochs": 5, "lr": 0.2})
            self.assertGreaterEqual(res["train_accuracy"], 0.9)
            pred = crf.crf_predict({"model_dir": out, "text": "ab"})
            self.assertEqual(pred["labels"], ["B", "I"])
            ev = crf.crf_evaluate({"model_dir": out, "dataset": data})
            self.assertEqual(ev["chars"], 80)
            rep = crf.crf_report({"model_dir": out, "dataset": data})
            self.assertEqual(rep["rows"], 80)
            correct = sum(rep["confusion"][k].get(k, 0) for k in rep["confusion"])
            self.assertAlmostEqual(rep["accuracy"], correct / 80)
            self.assertEqual(set(rep["labels"]), {"B", "I", "O"})

    # {"責務":{"test_invalid_inputs":"不正な設定・データ・成果物を ValueError にすることを確かめる"}}
    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = os.path.join(tmp, "bad.tsv")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("ab\tB\n")
            with self.assertRaises(ValueError):
                crf.crf_train({"dataset": bad, "out_dir": tmp})
            with self.assertRaises(ValueError):
                crf.crf_train({"dataset": bad, "out_dir": tmp, "epochs": 0})
            with self.assertRaises(ValueError):
                crf.load(tmp)
            with self.assertRaises(ValueError):
                crf.crf_predict({"model_dir": tmp, "text": ""})

    def test_setting_boundaries_are_enforced(self):
        # {"責務":{"test_setting_boundaries_are_enforced":"epochs の 1・200 は通り、0・201、lr の 0・負・真偽値、seed の範囲外は拒否される（U251）"}}
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "ok.tsv")
            with open(data, "w", encoding="utf-8") as f:
                f.write("a\tB\nb\tI\n\nb\tI\na\tB\n")
            for ok in ({"epochs": 1}, {"epochs": 200}):
                out = os.path.join(tmp, f"o{ok['epochs']}")
                crf.crf_train({"dataset": data, "out_dir": out, **ok})
            bad_settings = [{"epochs": 201}, {"lr": 0}, {"lr": -0.1}, {"lr": True},
                            {"seed": 2**31}]
            for bad in bad_settings:
                with self.assertRaises(ValueError):
                    crf.crf_train({"dataset": data, "out_dir": os.path.join(tmp, "x"), **bad})

    # {"責務":{"test_empty_text_is_refused":"空の文字列の予測は拒否される（U251）"}}
    def test_empty_text_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "ok.tsv")
            with open(data, "w", encoding="utf-8") as f:
                f.write("a\tB\nb\tI\n")
            crf.crf_train({"dataset": data, "out_dir": tmp, "epochs": 1})
            with self.assertRaises(ValueError):
                crf.crf_predict({"model_dir": tmp, "text": ""})


if __name__ == "__main__":
    unittest.main()
