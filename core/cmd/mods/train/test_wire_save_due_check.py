# wire_save_due_check の試験（unittest）。正常系（倍数で True・倍数でなく False）、境界（step=0、step=every、every=1）、範囲外（step 負・every 0）、必須キー欠落、型違い（bool・float・str）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_save_due_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["step が every の倍数の時に {\"result\": True} になることを確かめる","倍数でない時に {\"result\": False} になることを確かめる","step が 0 の時は保存対象にならず False になることを確かめる","every が 1 の時は正の step が全て True になることを確かめる","step が負、または every が 0 の時に neo 側の ValueError になることを確かめる","必須キー（step・every）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーが無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_save_due_check as wire


class TestWireSaveDueCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: step が every の倍数なら保存対象として {"result": True} を返す
    def test_run_multiple_returns_true(self):
        result = wire.run({"step": 10, "every": 5})
        self.assertEqual(result, {"result": True})

    # 正常系: step が every の倍数でなければ {"result": False} を返す
    def test_run_non_multiple_returns_false(self):
        result = wire.run({"step": 7, "every": 5})
        self.assertEqual(result, {"result": False})

    # 境界: step が 0 の時は every の倍数でも保存対象にならず False になる
    def test_run_step_zero_returns_false(self):
        result = wire.run({"step": 0, "every": 3})
        self.assertEqual(result, {"result": False})

    # 境界: step が every と等しい時は倍数なので True になる
    def test_run_step_equal_every_returns_true(self):
        result = wire.run({"step": 4, "every": 4})
        self.assertEqual(result, {"result": True})

    # 境界: every が 1 の時は正の step が全て True になる
    def test_run_every_one_is_true_for_positive_step(self):
        for step in (1, 2, 99):
            with self.subTest(step=step):
                self.assertEqual(wire.run({"step": step, "every": 1}), {"result": True})

    # 範囲外: step が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"step": -1, "every": 2})

    # 範囲外: every が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_every_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"step": 4, "every": 0})

    # 省略: params を省略すると空の dict とみなされ、step が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（step・every）が無い時は ValueError にする
    def test_run_missing_keys_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"every": 2})
        with self.assertRaises(ValueError):
            wire.run({"step": 2})

    # 型が違う時（bool・float・str）は ValueError にする（bool は整数として扱わない）
    def test_run_wrong_types_raise_value_error(self):
        bad_cases = (
            {"step": True, "every": 2},
            {"step": 4, "every": False},
            {"step": 2.0, "every": 2},
            {"step": "4", "every": 2},
            {"step": 4, "every": "2"},
        )
        for params in bad_cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([4, 2])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda step, every: True):
            out = wire.run({"step": 4, "every": 2})
        self.assertEqual(out, {"result": True})

    # 余分なキーは関数の引数ではないので無視され、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"step": 6, "every": 3, "extra": "x"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"step": 10, "every": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_save_due_check_op")


if __name__ == "__main__":
    unittest.main()
