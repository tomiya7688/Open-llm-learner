# wire_chat_quiet_hours_check の試験（unittest）。正常系・範囲外（0 と 23 の境界、24 超過、負の値、両方の範囲外）、必須キー欠落、型違い（str・float・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_quiet_hours_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["開始・終了が 0〜23 の時に ok になることを確かめる","範囲外（24 以上、負の値）の時に ok が False になり problems に入ることを確かめる","境界（0 と 23）は ok になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_quiet_hours_check as wire


class TestWireChatQuietHoursCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 開始と終了が範囲内の時は ok になり、problems は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"start": 22, "end": 7})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 終了が 24 の時は ok が False になり、「終了」の理由が一件入る
    def test_run_reports_problem_when_end_over_range(self):
        result = wire.run({"start": 22, "end": 24})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("終了", result["problems"][0])

    # 範囲外: 開始が負の値の時は ok が False になり、「開始」の理由が一件入る
    def test_run_reports_problem_when_start_negative(self):
        result = wire.run({"start": -1, "end": 7})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("開始", result["problems"][0])

    # 範囲外: 両方が範囲外なら、理由が二件入る
    def test_run_reports_two_problems_when_both_out_of_range(self):
        result = wire.run({"start": 24, "end": -5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 境界: 0 と 23 は範囲内として ok になる
    def test_run_accepts_boundary_values(self):
        self.assertEqual(wire.run({"start": 0, "end": 23}), {"ok": True, "problems": []})

    # 境界: 24 はちょうど超過なので ok が False になる
    def test_run_rejects_just_above_upper_bound(self):
        result = wire.run({"start": 23, "end": 24})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（start）が無い時は ValueError にする
    def test_run_missing_start_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"end": 7})

    # 必須キー（end）が無い時は ValueError にする
    def test_run_missing_end_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": 22})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"hour": 22, "end": 7})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("22", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"start": bad, "end": 7})
                with self.assertRaises(ValueError):
                    wire.run({"start": 22, "end": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"start": True, "end": 7})
        with self.assertRaises(ValueError):
            wire.run({"start": 22, "end": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([22, 7])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda start, end: True):
            result = wire.run({"start": 1, "end": 2})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"start": 24, "end": 7}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_quiet_hours_check_op")


if __name__ == "__main__":
    unittest.main()
