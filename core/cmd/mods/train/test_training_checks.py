# 学習途中の検証（U3720）の試験。空の出力・長さの比率・入力の検査を確かめる。
# {"責務":{"module":"stability_report の空の数・最大最小長・ok の判定、比率の既定と指定、入力の検査"}}
import unittest

import training_checks


class StabilityReportTest(unittest.TestCase):
    # {"責務":{"test_stable_outputs_are_ok":"長さがそろった出力は ok を真にする"}}
    def test_stable_outputs_are_ok(self):
        out = training_checks.stability_report(["abcd", "abc", "abcdef"])
        self.assertEqual(out, {"empty": 0, "max_len": 6, "min_len": 3, "ok": True})

    # {"責務":{"test_empty_output_is_not_ok":"空の出力があれば数えて ok を偽にする"}}
    def test_empty_output_is_not_ok(self):
        out = training_checks.stability_report(["abc", "", "abd"])
        self.assertEqual(out["empty"], 1)
        self.assertEqual(out["min_len"], 0)
        self.assertFalse(out["ok"])

    # {"責務":{"test_length_ratio_default_is_three":"最大長が最小長の 3 倍を超えると ok を偽にする（既定）"}}
    def test_length_ratio_default_is_three(self):
        self.assertTrue(training_checks.stability_report(["a", "aaa"])["ok"])
        self.assertFalse(training_checks.stability_report(["a", "aaaa"])["ok"])

    # {"責務":{"test_length_ratio_can_be_given":"比率を指定した時はその値で判定する"}}
    def test_length_ratio_can_be_given(self):
        self.assertFalse(training_checks.stability_report(["ab", "abcde"], max_len_ratio=2.0)["ok"])
        self.assertTrue(training_checks.stability_report(["ab", "abcde"], max_len_ratio=2.5)["ok"])

    # {"責務":{"test_single_output_is_ok":"1 件だけなら比率の判定は必ず通る"}}
    def test_single_output_is_ok(self):
        out = training_checks.stability_report(["hello"])
        self.assertEqual(out, {"empty": 0, "max_len": 5, "min_len": 5, "ok": True})

    # {"責務":{"test_rejects_bad_input":"空の一覧・一覧でない・文字列でない要素・正でない比率は ValueError にする"}}
    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            training_checks.stability_report([])
        with self.assertRaises(ValueError):
            training_checks.stability_report("abc")
        with self.assertRaises(ValueError):
            training_checks.stability_report(["abc", None])
        with self.assertRaises(ValueError):
            training_checks.stability_report(["abc"], max_len_ratio=0)
        with self.assertRaises(ValueError):
            training_checks.stability_report(["abc"], max_len_ratio=True)


if __name__ == "__main__":
    unittest.main()
