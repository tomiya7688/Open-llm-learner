# wire_style_guide_check の試験（unittest）。正常系（上限内・上限ちょうど・上限超過）、境界（長さ 0）、範囲外（長さ負・上限 0）、省略と非 dict の params、必須キー欠落、型違い（bool・文字列・浮動小数）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_style_guide_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限内なら ok が True で problems が空になることを確かめる","上限ちょうどは ok が True になることを確かめる","上限を超えたら ok が False で問題が一件になることを確かめる","長さ 0 は ok が True になることを確かめる","長さが負・上限が 0 の時に neo 側の ValueError になることを確かめる","必須キー（length・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・浮動小数）に ValueError になることを確かめる","params を省略すると必須キー欠落で ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_style_guide_check as wire


class TestWireStyleGuideCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 長さが上限より短ければ ok が True で problems は空
    def test_run_ok_when_under_limit(self):
        result = wire.run({"length": 3, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 長さが上限とちょうど同じなら許容され ok が True になる
    def test_run_ok_when_equal_to_limit(self):
        result = wire.run({"length": 5, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 長さが上限を超えたら ok が False で、問題が一件の一覧になる
    def test_run_reports_problem_when_over_limit(self):
        result = wire.run({"length": 6, "limit": 5})
        self.assertEqual(result, {"ok": False, "problems": ["文が長い"]})

    # 境界: 長さ 0 は有効で、上限 1 以上なら ok が True になる
    def test_run_zero_length_is_ok(self):
        result = wire.run({"length": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 長さが負なら neo 側の ValueError がそのまま出る
    def test_run_negative_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": -1, "limit": 5})

    # 範囲外: 上限が 0 なら neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": 1, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（length）が無い時は ValueError にする
    def test_run_missing_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 5})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": 3})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": True, "limit": 5})
        with self.assertRaises(ValueError):
            wire.run({"length": 3, "limit": False})

    # 型が違う時（文字列・浮動小数）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("3", 2.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"length": bad, "limit": 5})
                with self.assertRaises(ValueError):
                    wire.run({"length": 3, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、必須キーだけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"length": 2, "limit": 5, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda length, limit: "ok"):
            out = wire.run({"length": 1, "limit": 5})
        self.assertEqual(out, {"result": "ok"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"length": 6, "limit": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_style_guide_check_op")


if __name__ == "__main__":
    unittest.main()
