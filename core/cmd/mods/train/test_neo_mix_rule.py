# neo_mix_rule.check_mix の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_mix_rule import check_mix


def _seg(method="a", dim=8, form="f1"):
    # 試験用の区間の辞書を作る
    return {"method": method, "dim": dim, "form": form}


# {"責務":{"TestCheckMix":"check_mix の正常・不正・空の入力を確かめる"},
#  "処理":["正常な並びが ok になることを確かめる","問題の文に区間番号が入ることを確かめる","不正な入力で TypeError と ValueError が出ることを確かめる"]}
class TestCheckMix(unittest.TestCase):
    # 一致する並びは問題なしになる
    def test_ok_when_adjacent_match(self):
        result = check_mix([_seg("a"), _seg("b"), _seg("c")])
        self.assertEqual(result, {"ok": True, "problems": []})

    # 区間が 1 個だけなら隣が無いので問題なし
    def test_single_segment_is_ok(self):
        self.assertEqual(check_mix([_seg()]), {"ok": True, "problems": []})

    # method が違っても dim と form が揃っていれば問題にしない
    def test_method_difference_is_not_a_problem(self):
        result = check_mix([_seg("a"), _seg("zzz")])
        self.assertTrue(result["ok"])

    # dim の違いは区間の番号付きで報告される
    def test_dim_mismatch_reports_segment_numbers(self):
        result = check_mix([_seg(dim=8), _seg(dim=16)])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("区間 1 と区間 2", result["problems"][0])
        self.assertIn("dim", result["problems"][0])

    # form の違いも区間の番号付きで報告される
    def test_form_mismatch_reports_segment_numbers(self):
        result = check_mix([_seg(form="f1"), _seg(form="f2")])
        self.assertFalse(result["ok"])
        self.assertIn("区間 1 と区間 2", result["problems"][0])
        self.assertIn("form", result["problems"][0])

    # 途中の区間の不一致は、その隣の組の番号で報告される
    def test_mismatch_in_middle_uses_correct_numbers(self):
        result = check_mix([_seg(), _seg(), _seg(form="g"), _seg(form="g")])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("区間 2 と区間 3", result["problems"][0])

    # 空の list は ValueError
    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_mix([])

    # list でない入力は TypeError
    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_mix(_seg())
        with self.assertRaises(TypeError):
            check_mix(None)

    # 区間が dict でなければ TypeError
    def test_segment_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_mix(["abc"])

    # 必須キーが欠けたら ValueError
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_mix([{"method": "a", "dim": 8}])

    # 値の型が違えば TypeError
    def test_wrong_value_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_mix([{"method": "a", "dim": "8", "form": "f"}])
        with self.assertRaises(TypeError):
            check_mix([{"method": 1, "dim": 8, "form": "f"}])
        with self.assertRaises(TypeError):
            check_mix([{"method": "a", "dim": True, "form": "f"}])
        with self.assertRaises(TypeError):
            check_mix([{"method": "a", "dim": 8, "form": None}])

    # dim が 0 以下、または method・form が空文字なら ValueError
    def test_out_of_range_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            check_mix([_seg(dim=0)])
        with self.assertRaises(ValueError):
            check_mix([_seg(method="")])
        with self.assertRaises(ValueError):
            check_mix([_seg(form="")])


if __name__ == "__main__":
    unittest.main()
