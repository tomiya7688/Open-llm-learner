# neo_eval_metric_label_u9047（U9047）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"指標の日本語ラベル、未知の指標、型エラーを試験する"}}
import unittest

from neo_eval_metric_label_u9047 import neo_eval_metric_label_u9047


class NeoEvalMetricLabelTest(unittest.TestCase):
    # {"責務":{"NeoEvalMetricLabelTest":"指標のラベル変換と拒否する入力を試験する"}}

    # 試験名: 4 種の指標を日本語ラベルにする
    def test_maps_four_metrics(self):
        self.assertEqual(neo_eval_metric_label_u9047("ppl"), "困惑度")
        self.assertEqual(neo_eval_metric_label_u9047("acc"), "正解率")
        self.assertEqual(neo_eval_metric_label_u9047("bleu"), "BLEU")
        self.assertEqual(neo_eval_metric_label_u9047("rouge"), "ROUGE")

    # 試験名: 対応表にない指標と大文字の指標は ValueError
    def test_rejects_unknown_metric(self):
        for bad in ("", "PPL", "f1", "perplexity"):
            with self.subTest(metric=bad):
                with self.assertRaises(ValueError):
                    neo_eval_metric_label_u9047(bad)

    # 試験名: str 以外は TypeError
    def test_rejects_wrong_type(self):
        for bad in (None, 1, ["ppl"], b"ppl"):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_eval_metric_label_u9047(bad)


if __name__ == "__main__":
    unittest.main()
