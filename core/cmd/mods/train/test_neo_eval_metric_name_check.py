import unittest

from neo_eval_metric_name_check import neo_eval_metric_name_check


class NeoEvalMetricNameCheckTest(unittest.TestCase):
    # 正常系: 許可された 3 指標と、その他の名前を確認する

    def test_loss_is_ok(self):
        self.assertEqual(neo_eval_metric_name_check("loss"), {"ok": True, "problems": []})

    def test_perplexity_is_ok(self):
        self.assertEqual(neo_eval_metric_name_check("perplexity"), {"ok": True, "problems": []})

    def test_accuracy_is_ok(self):
        self.assertEqual(neo_eval_metric_name_check("accuracy"), {"ok": True, "problems": []})

    def test_unknown_metric_is_not_ok(self):
        self.assertEqual(
            neo_eval_metric_name_check("bleu"),
            {"ok": False, "problems": ["未知の指標"]},
        )

    def test_empty_string_is_not_ok(self):
        self.assertEqual(
            neo_eval_metric_name_check(""),
            {"ok": False, "problems": ["未知の指標"]},
        )

    def test_uppercase_is_not_normalized(self):
        self.assertFalse(neo_eval_metric_name_check("Loss")["ok"])

    def test_surrounding_spaces_are_not_trimmed(self):
        self.assertFalse(neo_eval_metric_name_check(" loss ")["ok"])

    def test_partial_match_is_not_ok(self):
        self.assertFalse(neo_eval_metric_name_check("loss_avg")["ok"])

    # 拒否系: 文字列以外の型を確認する

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_name_check(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_name_check(1)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_name_check(True)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_name_check(b"loss")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_name_check(["loss"])

    def test_rejects_dict(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_name_check({"name": "loss"})

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_name_check(0.5)

    def test_rejects_tuple(self):
        with self.assertRaises(TypeError):
            neo_eval_metric_name_check(("loss",))


if __name__ == "__main__":
    unittest.main()
