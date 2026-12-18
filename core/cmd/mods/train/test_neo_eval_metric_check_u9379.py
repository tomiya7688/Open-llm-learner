import json
import os
import unittest

from neo_eval_metric_check_u9379 import neo_eval_metric_check_u9379


class NeoEvalMetricCheckU9379Test(unittest.TestCase):
    def test_対応する4指標は_ok(self):
        for metric in ("loss", "accuracy", "perplexity", "rouge"):
            self.assertEqual(
                neo_eval_metric_check_u9379(metric), {"ok": True, "problems": []}
            )

    def test_未対応の指標はproblemsに入る(self):
        result = neo_eval_metric_check_u9379("f1")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_大文字小文字は区別する(self):
        self.assertFalse(neo_eval_metric_check_u9379("Loss")["ok"])

    def test_非strはTypeError(self):
        for bad in (1, None, True):
            with self.assertRaises(TypeError):
                neo_eval_metric_check_u9379(bad)

    def test_JSON風コメントが読める(self):
        path = os.path.join(os.path.dirname(__file__), "neo_eval_metric_check_u9379.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        comment = [ln for ln in lines if ln.startswith("# {")]
        self.assertEqual(len(comment), 1)
        data = json.loads(comment[0][2:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
