# wire_rounding_digits_check の試験（unittest）。正常系（範囲内・範囲の両端）、範囲外（問題の一覧）、必須キー欠落、型違い（bool・float・str・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_rounding_digits_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（0・3・6）で ok が True と空の problems になることを確かめる","範囲外（-1・7）で ok が False と問題の一覧になることを確かめる","必須キー（digits）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_rounding_digits_check as wire


class TestWireRoundingDigitsCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲の下端 0 は問題なしになる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"digits": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲の上端 6 は問題なしになる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"digits": 6})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲内の中間値 3 は問題なしになる
    def test_run_accepts_middle_value(self):
        result = wire.run({"digits": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上端を一つ超えた 7 は ok が False で問題が一件の一覧になる
    def test_run_rejects_above_upper_bound(self):
        result = wire.run({"digits": 7})
        self.assertEqual(result, {"ok": False, "problems": ["桁数が範囲外"]})

    # 範囲外: 負の値 -1 は ok が False で問題が一件の一覧になる
    def test_run_rejects_negative(self):
        result = wire.run({"digits": -1})
        self.assertEqual(result, {"ok": False, "problems": ["桁数が範囲外"]})

    # 省略: params を省略すると空の dict とみなされ、digits が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（digits）が無い時は ValueError にする
    def test_run_missing_digits_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 3})

    # 型が違う時（bool・float・str・None）は ValueError にする（bool は int として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        for bad in (True, False, 3.0, "3", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"digits": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"digits": 3}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda digits: True):
            out = wire.run({"digits": 3})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（範囲外の入力でも確かめる）
    def test_run_does_not_modify_params(self):
        params = {"digits": 7}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # run は同じ入力に対して同じ結果を返す（副作用がないこと）
    def test_run_is_deterministic(self):
        first = wire.run({"digits": 2})
        second = wire.run({"digits": 2})
        self.assertEqual(first, second)

    # 余分なキーは無視され、digits だけで判定される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"digits": 4, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_rounding_digits_check_op")


if __name__ == "__main__":
    unittest.main()
