# wire_translation_length_ratio_check の試験（unittest）。範囲内・短すぎ・長すぎ・境界の一致・原文が空・比率の範囲の不正・必須キー欠落・型違い（bool・str）・int の受け入れ・非 dict の params・省略・非 dict の結果の包み・params が変更されないこと・OP_NAME の値を確かめる。
# {"責務":{"module":"wire_translation_length_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内は ok が True で問題が空になることを確かめる","訳文が短すぎる時と長すぎる時に問題が記録されることを確かめる","比率が下限と上限にちょうど等しい時は合格になることを確かめる","原文が空の時は ratio が None で不合格になることを確かめる","比率の範囲が不正な時に ValueError になることを確かめる","必須キーが無い時と型が違う時に ValueError になることを確かめる","int の比率を受け入れることを確かめる","params が dict でない時と省略時の振る舞いを確かめる","戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_translation_length_ratio_check as wire


class TestWireTranslationLengthRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 比率が範囲内なら ok が True で問題は空になる（原文 4 字・訳文 4 字、比率 1.0）
    def test_in_range_is_ok(self):
        result = wire.run({"source": "abcd", "target": "wxyz", "min_ratio": 0.5, "max_ratio": 2.0})
        self.assertEqual(result, {"ok": True, "ratio": 1.0, "problems": []})

    # 範囲外: 訳文が短すぎると「省略の疑い」の問題が一件になり、ok は False になる
    def test_too_short_reports_omission(self):
        result = wire.run({"source": "abcdefgh", "target": "ab", "min_ratio": 0.5, "max_ratio": 2.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("省略の疑い", result["problems"][0])

    # 範囲外: 訳文が長すぎると「水増しの疑い」の問題が一件になり、ok は False になる
    def test_too_long_reports_padding(self):
        result = wire.run({"source": "ab", "target": "abcdefgh", "min_ratio": 0.5, "max_ratio": 2.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("水増しの疑い", result["problems"][0])

    # 境界: 比率が下限にちょうど等しい時は合格になる（原文 4 字・訳文 2 字、比率 0.5）
    def test_boundary_equal_min_is_ok(self):
        result = wire.run({"source": "abcd", "target": "ab", "min_ratio": 0.5, "max_ratio": 2.0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 比率が上限にちょうど等しい時は合格になる（原文 2 字・訳文 4 字、比率 2.0）
    def test_boundary_equal_max_is_ok(self):
        result = wire.run({"source": "ab", "target": "abcd", "min_ratio": 0.5, "max_ratio": 2.0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 訳文が空で原文がある時は比率 0.0 となり、下限未満の問題になる
    def test_empty_target_is_too_short(self):
        result = wire.run({"source": "abc", "target": "", "min_ratio": 0.5, "max_ratio": 2.0})
        self.assertFalse(result["ok"])
        self.assertEqual(result["ratio"], 0.0)
        self.assertIn("省略の疑い", result["problems"][0])

    # 範囲外: 原文が空なら ratio は None、ok は False、問題は「原文が空です」の一件になる
    def test_empty_source_is_not_ok(self):
        result = wire.run({"source": "", "target": "abc", "min_ratio": 0.5, "max_ratio": 2.0})
        self.assertEqual(result, {"ok": False, "ratio": None, "problems": ["原文が空です"]})

    # 範囲外: 比率の下限が 0 以下、または下限が上限より大きい時は ValueError にする
    def test_bad_ratio_bounds_raise_value_error(self):
        for lo, hi in ((0, 2.0), (-1.0, 2.0), (2.0, 0.5)):
            with self.subTest(lo=lo, hi=hi):
                with self.assertRaises(ValueError):
                    wire.run({"source": "ab", "target": "ab", "min_ratio": lo, "max_ratio": hi})

    # 範囲外: 比率が inf や nan の時は ValueError にする
    def test_non_finite_bounds_raise_value_error(self):
        for bad in (float("inf"), float("nan")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"source": "ab", "target": "ab", "min_ratio": bad, "max_ratio": 2.0})

    # 必須キー（max_ratio）が無い時は ValueError にする
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"source": "ab", "target": "ab", "min_ratio": 0.5})

    # 型違い: 原文や訳文が str でない時は ValueError にする（int・None を含む）
    def test_non_str_text_raises_value_error(self):
        for bad in (1, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"source": bad, "target": "ab", "min_ratio": 0.5, "max_ratio": 2.0})

    # 型違い: 比率に bool や str を渡した時は ValueError にする（bool は数値として扱わない）
    def test_bool_and_str_ratio_raise_value_error(self):
        cases = (
            {"source": "ab", "target": "ab", "min_ratio": True, "max_ratio": 2.0},
            {"source": "ab", "target": "ab", "min_ratio": 0.5, "max_ratio": False},
            {"source": "ab", "target": "ab", "min_ratio": "0.5", "max_ratio": 2.0},
        )
        for params in cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 受け入れ: 比率に int を渡しても float として受け入れられ、範囲内なら ok になる
    def test_int_bounds_are_accepted(self):
        result = wire.run({"source": "ab", "target": "abcd", "min_ratio": 1, "max_ratio": 3})
        self.assertTrue(result["ok"])
        self.assertEqual(result["ratio"], 2.0)

    # 型違い: params が list や None の時は TypeError にする（省略とは区別する）
    def test_non_dict_params_raise_type_error(self):
        for bad in ([{"source": "ab"}], None, "ab"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_omitted_params_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda source, target, min_ratio, max_ratio: True):
            out = wire.run({"source": "ab", "target": "ab", "min_ratio": 0.5, "max_ratio": 2.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（int を float に変えても元の dict は変わらない）
    def test_run_does_not_modify_params(self):
        params = {"source": "ab", "target": "abcd", "min_ratio": 1, "max_ratio": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_translation_length_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
