# wire_chat_top_p_check の試験（unittest）。正常系、範囲外（0・超過・負の値・NaN）、境界（1 ちょうど・int の 1）、必須キー欠落、型違い（str・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_top_p_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["0 より大きく 1 以下の時に ok になることを確かめる","範囲外（0・1 より大きい・負の値・NaN）の時に ok が False になり problems に一件入ることを確かめる","上限ちょうど（1 と 1.0）は ok になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_top_p_check as wire


class TestWireChatTopPCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0 より大きく 1 以下の時は ok になり、problems は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"top_p": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は範囲外（0 より大きいことが条件）なので、「top_p が範囲外」が一件入る
    def test_run_reports_problem_at_zero(self):
        result = wire.run({"top_p": 0.0})
        self.assertEqual(result, {"ok": False, "problems": ["top_p が範囲外"]})

    # 範囲外: 1 を超える値は ok が False になり、「top_p が範囲外」が一件入る
    def test_run_reports_problem_when_over_one(self):
        result = wire.run({"top_p": 1.5})
        self.assertEqual(result, {"ok": False, "problems": ["top_p が範囲外"]})

    # 範囲外: 負の値は ok が False になる（ValueError にはならない）
    def test_run_reports_problem_when_negative(self):
        result = wire.run({"top_p": -0.1})
        self.assertEqual(result, {"ok": False, "problems": ["top_p が範囲外"]})

    # 範囲外: NaN は比較が偽になるため、範囲外として ok が False になる
    def test_run_reports_problem_when_nan(self):
        result = wire.run({"top_p": float("nan")})
        self.assertEqual(result, {"ok": False, "problems": ["top_p が範囲外"]})

    # 境界: 上限ちょうど 1.0 は許容され ok になる
    def test_run_accepts_upper_bound_float(self):
        result = wire.run({"top_p": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限ちょうどの int の 1 も数値として受け入れ、ok になる
    def test_run_accepts_int_one(self):
        result = wire.run({"top_p": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0 より少しだけ大きい値は ok になる
    def test_run_accepts_just_above_zero(self):
        result = wire.run({"top_p": 1e-9})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（top_p）が無い時は ValueError にする
    def test_run_missing_top_p_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"topp": 0.5})

    # 型が違う時（数値でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("0.5", None, ["a"], {"x": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"top_p": bad})

    # bool は数値として扱わず、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"top_p": True})
        with self.assertRaises(ValueError):
            wire.run({"top_p": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda top_p: True):
            result = wire.run({"top_p": 0.5})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"top_p": 1.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_top_p_check_op")


if __name__ == "__main__":
    unittest.main()
