import unittest

from neo_eval_metric_label import neo_eval_metric_label


class NeoEvalMetricLabelTest(unittest.TestCase):
    # 正常系: 4 種の指標を日本語のラベルに変換する

    def test_maps_four_metrics(self):
        self.assertEqual(neo_eval_metric_label("perplexity"), "困惑度")
        self.assertEqual(neo_eval_metric_label("accuracy"), "正解率")
        self.assertEqual(neo_eval_metric_label("bleu"), "BLEU")
        self.assertEqual(neo_eval_metric_label("rouge"), "ROUGE")

    # 拒否系: 未知の指標と型違いを確認する

    def test_rejects_unknown_metric(self):
        with self.assertRaises(ValueError):
            neo_eval_metric_label("f1")
        with self.assertRaises(ValueError):
            neo_eval_metric_label("")

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_label(1)
        with self.assertRaises(TypeError):
            neo_eval_metric_label(None)


if __name__ == "__main__":
    unittest.main()
