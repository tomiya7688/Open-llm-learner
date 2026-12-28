# retention_gate.check_retention の試験（Issue #88）。許容差内の低下、超過、並び順、平均、稀なケース、入力の誤りを確かめる。
# {"責務":{"test_retention_gate":"回帰ゲートの判定を、正常系と入力の誤りの両方で確かめる"},
#  "処理":["許容差内と超過の低下を分けて確かめる","並び順（低下量の降順、同じ時はケース名順）を確かめる","稀なケースの扱いを確かめる","平均と ok の値を確かめる","入力の誤りが ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retention_gate  # noqa: E402


class RetentionGateTest(unittest.TestCase):
    # {"責務":{"_check":"check_retention を呼ぶ短い補助"},
    #  "処理":["引数をそのまま check_retention に渡す"],
    #  "引数":{"before":"変更前","after":"変更後","tolerance":"許容差","rare":"稀なケース（省略可）"},
    #  "戻り値":"判定結果の辞書",
    #  "副作用":"なし",
    #  "エラー":"check_retention の ValueError をそのまま返す"}
    def _check(self, before, after, tolerance, rare=None):
        return retention_gate.check_retention(before, after, tolerance, rare)

    # {"責務":{"test_no_drop_is_ok":"低下がない時は ok が True で、劣化の列が空であることを確かめる"},
    #  "処理":["同じスコアで判定する","ok・regressed・rare_regressed を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_no_drop_is_ok(self):
        result = self._check({"a": 0.5, "b": 0.8}, {"a": 0.5, "b": 0.8}, 0.0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["regressed"], [])
        self.assertEqual(result["rare_regressed"], [])

    # {"責務":{"test_drop_within_tolerance_is_ok":"許容差以内の低下は劣化にならないことを確かめる"},
    #  "処理":["低下0.05を許容差0.1で判定する","ok が True で regressed が空であることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_drop_within_tolerance_is_ok(self):
        result = self._check({"a": 0.9}, {"a": 0.85}, 0.1)
        self.assertTrue(result["ok"])
        self.assertEqual(result["regressed"], [])

    # {"責務":{"test_drop_beyond_tolerance_is_regressed":"許容差を超えた低下が regressed に入り、ok が False になることを確かめる"},
    #  "処理":["低下0.3を許容差0.1で判定する","regressed の case と drop を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_drop_beyond_tolerance_is_regressed(self):
        result = self._check({"a": 0.9}, {"a": 0.6}, 0.1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["regressed"][0]["case"], "a")
        self.assertAlmostEqual(result["regressed"][0]["drop"], 0.3)

    # {"責務":{"test_equal_to_tolerance_is_not_regressed":"低下が許容差とちょうど同じ時は劣化にしないことを確かめる"},
    #  "処理":["低下0.25を許容差0.25で判定する","regressed が空であることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_equal_to_tolerance_is_not_regressed(self):
        result = self._check({"a": 0.75}, {"a": 0.5}, 0.25)
        self.assertEqual(result["regressed"], [])
        self.assertTrue(result["ok"])

    # {"責務":{"test_improvement_is_not_regressed":"スコアが上がったケースは劣化にならないことを確かめる"},
    #  "処理":["後の方が高いスコアで判定する","regressed が空であることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_improvement_is_not_regressed(self):
        result = self._check({"a": 0.2}, {"a": 0.9}, 0.0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["regressed"], [])

    # {"責務":{"test_regressed_sorted_by_drop_desc":"regressed が低下量の降順に並ぶことを確かめる"},
    #  "処理":["三つのケースで低下量を変えて判定する","並び順を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_regressed_sorted_by_drop_desc(self):
        before = {"a": 1.0, "b": 1.0, "c": 1.0}
        after = {"a": 0.8, "b": 0.5, "c": 0.7}
        result = self._check(before, after, 0.0)
        self.assertEqual([item["case"] for item in result["regressed"]], ["b", "c", "a"])

    # {"責務":{"test_same_drop_sorted_by_case_name":"低下量が同じケースはケース名の昇順になることを確かめる"},
    #  "処理":["同じ低下量の二つのケースで判定する","ケース名順を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_same_drop_sorted_by_case_name(self):
        result = self._check({"z": 1.0, "m": 1.0}, {"z": 0.5, "m": 0.5}, 0.0)
        self.assertEqual([item["case"] for item in result["regressed"]], ["m", "z"])

    # {"責務":{"test_mean_values":"平均の値が before と after の算術平均になることを確かめる"},
    #  "処理":["二つのケースで判定する","mean_before と mean_after を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_mean_values(self):
        result = self._check({"a": 0.2, "b": 0.6}, {"a": 0.4, "b": 0.8}, 1.0)
        self.assertAlmostEqual(result["mean_before"], 0.4)
        self.assertAlmostEqual(result["mean_after"], 0.6)

    # {"責務":{"test_mean_kept_but_protected_regressed":"平均が上がっていても、個別のケースの劣化で ok が False になることを確かめる"},
    #  "処理":["平均が上がる二つのケースで判定する","ok が False で regressed に劣化したケースが入ることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_mean_kept_but_protected_regressed(self):
        result = self._check({"a": 0.5, "b": 0.5}, {"a": 0.2, "b": 0.95}, 0.1)
        self.assertGreater(result["mean_after"], result["mean_before"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["regressed"][0]["case"], "a")

    # {"責務":{"test_rare_small_drop_is_rejected":"稀なケースは許容差以内でも低下があれば rare_regressed に入ることを確かめる"},
    #  "処理":["稀なケースに0.01の低下を与え許容差0.1で判定する","rare_regressed と ok を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_rare_small_drop_is_rejected(self):
        result = self._check({"r": 0.5, "x": 0.5}, {"r": 0.49, "x": 0.5}, 0.1, rare=["r"])
        self.assertEqual(result["rare_regressed"], ["r"])
        self.assertEqual(result["regressed"], [])
        self.assertFalse(result["ok"])

    # {"責務":{"test_rare_no_drop_passes":"稀なケースに低下がなければ rare_regressed が空で ok が True になることを確かめる"},
    #  "処理":["稀なケースを変えずに判定する","rare_regressed と ok を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_rare_no_drop_passes(self):
        result = self._check({"r": 0.5, "x": 0.5}, {"r": 0.5, "x": 0.4}, 0.2, rare=["r"])
        self.assertEqual(result["rare_regressed"], [])
        self.assertTrue(result["ok"])

    # {"責務":{"test_rare_none_equals_omitted":"rare に None を渡しても省略と同じ結果になることを確かめる"},
    #  "処理":["None と省略で判定し、結果が同じことを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_rare_none_equals_omitted(self):
        before, after = {"a": 0.5}, {"a": 0.4}
        self.assertEqual(self._check(before, after, 0.0, None), self._check(before, after, 0.0))

    # {"責務":{"test_rare_duplicates_removed_and_sorted":"rare の重複が除かれ、名前順に並ぶことを確かめる"},
    #  "処理":["重複と順序の違う rare で判定する","rare_regressed を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_rare_duplicates_removed_and_sorted(self):
        before = {"p": 0.5, "q": 0.5}
        after = {"p": 0.4, "q": 0.4}
        result = self._check(before, after, 1.0, rare=["q", "p", "q"])
        self.assertEqual(result["rare_regressed"], ["p", "q"])

    # {"責務":{"test_tolerance_zero_flags_any_drop":"許容差0では、わずかな低下も regressed になることを確かめる"},
    #  "処理":["低下0.001を許容差0で判定する","regressed に入ることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_tolerance_zero_flags_any_drop(self):
        result = self._check({"a": 0.5}, {"a": 0.499}, 0)
        self.assertEqual(len(result["regressed"]), 1)

    # {"責務":{"test_int_scores_accepted":"0と1の整数スコアを受け付けることを確かめる"},
    #  "処理":["整数のスコアで判定する","ok と平均を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_int_scores_accepted(self):
        result = self._check({"a": 1, "b": 0}, {"a": 1, "b": 0}, 0)
        self.assertTrue(result["ok"])
        self.assertAlmostEqual(result["mean_before"], 0.5)

    # {"責務":{"test_mismatched_keys_rejected":"before と after のケース名が違う時は ValueError になることを確かめる"},
    #  "処理":["キーが違う二つの辞書で判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_mismatched_keys_rejected(self):
        with self.assertRaises(ValueError):
            self._check({"a": 0.5}, {"b": 0.5}, 0.0)

    # {"責務":{"test_out_of_range_score_rejected":"0〜1の範囲外のスコアは ValueError になることを確かめる"},
    #  "処理":["1.2 のスコアで判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_out_of_range_score_rejected(self):
        with self.assertRaises(ValueError):
            self._check({"a": 1.2}, {"a": 0.5}, 0.0)

    # {"責務":{"test_nan_score_rejected":"NaN のスコアは ValueError になることを確かめる"},
    #  "処理":["NaN のスコアで判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_nan_score_rejected(self):
        with self.assertRaises(ValueError):
            self._check({"a": float("nan")}, {"a": 0.5}, 0.0)

    # {"責務":{"test_bool_score_rejected":"真偽値のスコアは ValueError になることを確かめる"},
    #  "処理":["True のスコアで判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_bool_score_rejected(self):
        with self.assertRaises(ValueError):
            self._check({"a": True}, {"a": 1.0}, 0.0)

    # {"責務":{"test_empty_scores_rejected":"空の辞書は ValueError になることを確かめる"},
    #  "処理":["空の before で判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_empty_scores_rejected(self):
        with self.assertRaises(ValueError):
            self._check({}, {}, 0.0)

    # {"責務":{"test_non_dict_rejected":"辞書でない before は ValueError になることを確かめる"},
    #  "処理":["リストを before にして判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_non_dict_rejected(self):
        with self.assertRaises(ValueError):
            self._check([0.5], {"a": 0.5}, 0.0)

    # {"責務":{"test_negative_tolerance_rejected":"負の許容差は ValueError になることを確かめる"},
    #  "処理":["許容差 -0.1 で判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_negative_tolerance_rejected(self):
        with self.assertRaises(ValueError):
            self._check({"a": 0.5}, {"a": 0.5}, -0.1)

    # {"責務":{"test_unknown_rare_rejected":"before と after にないケース名の rare は ValueError になることを確かめる"},
    #  "処理":["存在しない rare 名で判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_unknown_rare_rejected(self):
        with self.assertRaises(ValueError):
            self._check({"a": 0.5}, {"a": 0.5}, 0.0, rare=["zzz"])

    # {"責務":{"test_rare_not_list_rejected":"rare が列でない時は ValueError になることを確かめる"},
    #  "処理":["文字列の rare で判定する","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_rare_not_list_rejected(self):
        with self.assertRaises(ValueError):
            self._check({"a": 0.5}, {"a": 0.5}, 0.0, rare="a")


if __name__ == "__main__":
    unittest.main()
