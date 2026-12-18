import json
import os
import unittest

from neo_eval_metric_label_u9378 import neo_eval_metric_label_u9378


class NeoEvalMetricLabelU9378Test(unittest.TestCase):
    def test_loss(self):
        self.assertEqual(neo_eval_metric_label_u9378("loss"), "損失")

    def test_accuracy(self):
        self.assertEqual(neo_eval_metric_label_u9378("accuracy"), "正解率")

    def test_perplexity(self):
        self.assertEqual(neo_eval_metric_label_u9378("perplexity"), "パープレキシティ")

    def test_rouge(self):
        self.assertEqual(neo_eval_metric_label_u9378("rouge"), "ROUGE")

    def test_未対応の指標はValueError(self):
        for bad in ("f1", "Loss", ""):
            with self.assertRaises(ValueError):
                neo_eval_metric_label_u9378(bad)

    def test_非strはTypeError(self):
        for bad in (1, None, True, b"loss"):
            with self.assertRaises(TypeError):
                neo_eval_metric_label_u9378(bad)

    def test_JSON風コメントが読める(self):
        path = os.path.join(os.path.dirname(__file__), "neo_eval_metric_label_u9378.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        comment = [ln for ln in lines if ln.startswith("# {")]
        self.assertEqual(len(comment), 1)
        data = json.loads(comment[0][2:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
