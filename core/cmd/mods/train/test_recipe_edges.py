# 判断 Task の指標と N-gram の境界値の試験。正解率 0 と 1、全件が同じ正解、空の評価、order の上限と下限、再現性を確かめる。
# {"責務":{"RecipeEdgeTest":"判断の指標と N-gram の境界値が、設計どおりの値と拒否を返すことを確かめる"},
#  "処理":["正解率の 0 と 1 を確かめる","空の評価を拒否する","全件が同じ正解の時の指標を確かめる","order の 1 を拒否し 2 を通す","同じ seed の生成が一致することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judgment  # noqa: E402
import ngram  # noqa: E402


class RecipeEdgeTest(unittest.TestCase):
    # {"責務":{"RecipeEdgeTest":"判断と N-gram の境界値"},"処理":["各境界を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_accuracy_zero_and_one(self):
        # 全件が正解なら正解率は 1、全件が外れなら 0
        self.assertEqual(judgment.report_from([("a", "a"), ("b", "b")])["accuracy"], 1.0)
        self.assertEqual(judgment.report_from([("a", "b"), ("b", "a")])["accuracy"], 0.0)

    def test_empty_evaluation_is_rejected(self):
        # 評価する行が無い時は ValueError
        with self.assertRaises(ValueError):
            judgment.report_from([])

    def test_single_label_all_correct(self):
        # 全件が同じ正解の時、そのラベルの適合率・再現率・F1 は 1 になる
        r = judgment.report_from([("pos", "pos"), ("pos", "pos")])
        self.assertEqual(r["labels"]["pos"]["precision"], 1.0)
        self.assertEqual(r["labels"]["pos"]["recall"], 1.0)
        self.assertEqual(r["labels"]["pos"]["f1"], 1.0)
        self.assertEqual(r["labels"]["pos"]["support"], 2)

    def test_label_never_predicted_has_zero_precision(self):
        # 予測されなかったラベルの適合率は 0 とし、0 で割らない
        r = judgment.report_from([("a", "b")])
        self.assertEqual(r["labels"]["a"]["precision"], 0.0)
        self.assertEqual(r["labels"]["a"]["recall"], 0.0)

    def test_ngram_order_boundary(self):
        # order は 2 以上。1 は拒否し、2 は通す
        data = list(b"abcabc")
        with self.assertRaises(ValueError):
            ngram.train_counts(data, 1)
        self.assertIsNotNone(ngram.train_counts(data, 2))

    def test_ngram_generate_same_seed_same_text(self):
        # 同じ seed と同じ表なら、生成は同じ文字列になる
        table = ngram.train_counts(list(b"the cat sat on the mat. " * 3), 3)
        a = ngram.generate(table, list(b"the "), 3, 0.1, 20, 7)
        b = ngram.generate(table, list(b"the "), 3, 0.1, 20, 7)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
