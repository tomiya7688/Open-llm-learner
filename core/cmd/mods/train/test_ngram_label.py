# 判断 Task の N-gram 版の試験（U189）。ラベルごとの表で文を振り分け、結びつきと入力の誤りを拒否する。
# {"責務":{"module":"ngram_label の学習・予測・評価と、task.json の結びつきの拒否を確かめる"},
#  "処理":["ラベル付きの行を一時フォルダに作る","学習し、予測と評価が正しいラベルを返すことを確かめる","誤った入力・別の Task への結びつきを拒否する"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import os
import tempfile
import unittest

import judgment
import ngram_label

ROWS = [
    "sports\tthe team scored a goal in the match",
    "sports\tthe player won the match with a late goal",
    "cooking\tadd salt and oil to the hot pan",
    "cooking\tchop the onion and stir it in the pan",
]


class NgramLabelTest(unittest.TestCase):
    # 二つのラベルの小さなデータで、往復と拒否を確かめる

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.data = os.path.join(cls.tmp.name, "rows.txt")
        with open(cls.data, "w", encoding="utf-8") as f:
            f.write("\n".join(ROWS) + "\n")
        cls.out = os.path.join(cls.tmp.name, "ng")
        cls.res = ngram_label.ngram_label_train({"dataset": cls.data, "out_dir": cls.out, "order": 3, "k": 0.1})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_training_binds_the_task(self):
        self.assertEqual(self.res["labels"], 2)
        self.assertTrue(os.path.exists(os.path.join(self.out, "task.json")))

    def test_predict_picks_the_matching_label(self):
        out = ngram_label.ngram_label_predict({"model_dir": self.out, "text": "a goal in the match"})
        self.assertEqual(out["label"], "sports")
        self.assertGreater(out["probability"], 0.5)
        out2 = ngram_label.ngram_label_predict({"model_dir": self.out, "text": "salt and onion in the pan"})
        self.assertEqual(out2["label"], "cooking")

    def test_probability_is_a_distribution_over_labels(self):
        p1 = ngram_label.ngram_label_predict({"model_dir": self.out, "text": "a goal in the match"})["probability"]
        p2 = 1.0 - p1
        self.assertTrue(0.0 < p1 < 1.0 and 0.0 < p2 < 1.0)

    def test_evaluate_on_training_rows_is_perfect(self):
        out = ngram_label.ngram_label_evaluate({"model_dir": self.out, "dataset": self.data})
        self.assertEqual(out["rows"], 4)
        self.assertEqual(out["accuracy"], 1.0)

    def test_bad_inputs_are_refused(self):
        with self.assertRaisesRegex(ValueError, "order は 2"):
            ngram_label.ngram_label_train({"dataset": self.data, "out_dir": self.tmp.name, "order": 1})
        with self.assertRaisesRegex(ValueError, "text は空でない"):
            ngram_label.ngram_label_predict({"model_dir": self.out, "text": ""})
        with self.assertRaisesRegex(ValueError, "order より短すぎ"):
            ngram_label.ngram_label_predict({"model_dir": self.out, "text": "a"})

    def test_k_must_be_finite_and_positive(self):
        # k は正の有限な数だけ許す（inf・負・0 は拒否、0.1 は通る）（U370）
        for bad in (float("inf"), -1, 0):
            with self.subTest(k=bad), self.assertRaises(ValueError):
                ngram_label.ngram_label_train({"dataset": self.data, "out_dir": self.tmp.name, "order": 3, "k": bad})
        ok = ngram_label.ngram_label_train({"dataset": self.data, "out_dir": self.tmp.name, "order": 3, "k": 0.1})
        self.assertEqual(ok["labels"], 2)

    def test_order_type_mismatch_is_an_input_error(self):
        # order に null・配列・真偽値を渡すと InputError（ValueError の子）で拒否する（U372）
        import trainer
        for bad in (None, [3], True):
            with self.subTest(order=bad), self.assertRaises(trainer.InputError):
                ngram_label.ngram_label_train({"dataset": self.data, "out_dir": self.tmp.name, "order": bad})

    def test_artifact_bound_to_another_runtime_is_refused(self):
        other = os.path.join(self.tmp.name, "other")
        os.makedirs(other)
        with open(os.path.join(self.out, "ngram_label.json"), encoding="utf-8") as f:
            data = f.read()
        with open(os.path.join(other, "ngram_label.json"), "w", encoding="utf-8") as f:
            f.write(data)
        judgment.bind_task(other, "linear-text")
        with self.assertRaisesRegex(ValueError, "ngram-label"):
            ngram_label.ngram_label_predict({"model_dir": other, "text": "a goal in the match"})


if __name__ == "__main__":
    unittest.main()
