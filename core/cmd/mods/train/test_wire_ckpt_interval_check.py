# wire_ckpt_interval_check の試験（unittest）。正常系・範囲外（下限・上限・負の値）、必須キー欠落、型違い（str・float・bool・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_ckpt_interval_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の保存間隔で ok になることを確かめる","下限ちょうど（1）と上限ちょうど（1000000）は ok になることを確かめる","範囲外（0・上限超え・負の値）は ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool・float・str・None を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_ckpt_interval_check as wire


class TestWireCkptIntervalCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の保存間隔は ok になり、problems は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"interval_steps": 500})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1 と上限 1000000 は ok になる
    def test_run_accepts_both_bounds(self):
        self.assertEqual(wire.run({"interval_steps": 1}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"interval_steps": 1000000}), {"ok": True, "problems": []})

    # 範囲外: 0 と上限超えは ok が False になり、問題が一件入る
    def test_run_reports_problem_for_zero_and_over_upper_bound(self):
        zero = wire.run({"interval_steps": 0})
        over = wire.run({"interval_steps": 1000001})
        self.assertFalse(zero["ok"])
        self.assertFalse(over["ok"])
        self.assertEqual(len(zero["problems"]), 1)
        self.assertEqual(len(over["problems"]), 1)

    # 範囲外: 負の値は例外ではなく problems に入って返る（neo 側の判断どおり）
    def test_run_negative_value_is_problem_not_exception(self):
        result = wire.run({"interval_steps": -5})
        self.assertFalse(result["ok"])
        self.assertIn("1〜1000000 ステップ", result["problems"][0])

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（interval_steps）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"interval": 500})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("500", 500.0, None, [500]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"interval_steps": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"interval_steps": True})
        with self.assertRaises(ValueError):
            wire.run({"interval_steps": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([500])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda interval_steps: True):
            result = wire.run({"interval_steps": 1})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"interval_steps": 0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_ckpt_interval_check_op")


if __name__ == "__main__":
    unittest.main()
