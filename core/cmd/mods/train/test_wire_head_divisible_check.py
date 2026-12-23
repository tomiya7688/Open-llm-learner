# wire_head_divisible_check の試験（unittest）。正常系（割り切れる・割り切れない）、境界（width と heads が 1）、範囲外（値が 1 未満）、必須キー欠落、型違い（文字列・浮動小数・bool）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_head_divisible_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["割り切れる時に ok が True で problems が空になることを確かめる","割り切れない時に ok が False で「頭の数で割り切れない」が入ることを確かめる","width と heads が 1 の境界を確かめる","値が 1 未満の時に neo 側の ValueError になることを確かめる","必須キー（width・heads）が無い時に ValueError になることを確かめる","型が違う時（文字列・浮動小数・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると空の dict とみなされ、必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_head_divisible_check as wire


class TestWireHeadDivisibleCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 幅が頭の数で割り切れれば ok が True で problems が空になる
    def test_run_divisible_returns_ok(self):
        result = wire.run({"width": 8, "heads": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 割り切れなければ ok が False で「頭の数で割り切れない」が一件入る
    def test_run_not_divisible_returns_problem(self):
        result = wire.run({"width": 10, "heads": 4})
        self.assertEqual(result, {"ok": False, "problems": ["頭の数で割り切れない"]})

    # 境界: 幅と頭の数が同じ値（割り切れる）の時は ok が True になる
    def test_run_equal_width_and_heads_is_ok(self):
        result = wire.run({"width": 7, "heads": 7})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 頭の数が 1 の時は、どの幅でも割り切れて ok が True になる
    def test_run_heads_one_is_always_ok(self):
        result = wire.run({"width": 13, "heads": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 幅が 1 で頭の数も 1 の時は ok が True になる
    def test_run_width_one_heads_one_is_ok(self):
        result = wire.run({"width": 1, "heads": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 幅が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_width_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 0, "heads": 1})

    # 範囲外: 頭の数が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_heads_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": 4, "heads": -2})

    # 必須キー（width か heads）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        for params in ({"heads": 2}, {"width": 4}, {}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（文字列・浮動小数・None）は ValueError にする
    def test_run_non_int_value_raises_value_error(self):
        for bad in ("8", 8.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"width": bad, "heads": 2})
                with self.assertRaises(ValueError):
                    wire.run({"width": 8, "heads": bad})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"width": True, "heads": 1})
        with self.assertRaises(ValueError):
            wire.run({"width": 4, "heads": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([8, 4])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda width, heads: True):
            out = wire.run({"width": 8, "heads": 4})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"width": 10, "heads": 4}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_head_divisible_check_op")


if __name__ == "__main__":
    unittest.main()
