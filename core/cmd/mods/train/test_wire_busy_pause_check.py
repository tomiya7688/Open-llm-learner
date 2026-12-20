# wire_busy_pause_check の試験（unittest）。正常系、必須キー欠落、型違い、params の型違い、戻り値の包み、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_busy_pause_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下・超過の正常系で結果を確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","params が変更されないことを確かめる","dict 以外の戻り値が result で包まれることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest
from unittest import mock

import wire_busy_pause_check as wire


class TestWireBusyPauseCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、戻り値の包み、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 使用率が上限以下なら ok になり、problems は空
    def test_run_returns_ok_when_under_limit(self):
        result = wire.run({"cpu_percent": 10, "limit": 50})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 使用率が上限を超えると ok が False で、problems に一件入る
    def test_run_reports_problem_when_over_limit(self):
        result = wire.run({"cpu_percent": 90, "limit": 50})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["混雑中のため一時停止"])

    # params を省略すると空の dict として扱われ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（cpu_percent または limit）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        for params in ({}, {"cpu_percent": 10}, {"limit": 50}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        cases = (
            {"cpu_percent": "10", "limit": 50},
            {"cpu_percent": 10.5, "limit": 50},
            {"cpu_percent": None, "limit": 50},
            {"cpu_percent": 10, "limit": "50"},
            {"cpu_percent": 10, "limit": None},
        )
        for params in cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 50])

    # params は変更されない（渡した dict の中身が増減しない）
    def test_run_does_not_modify_params(self):
        params = {"cpu_percent": 90, "limit": 50}
        wire.run(params)
        self.assertEqual(params, {"cpu_percent": 90, "limit": 50})

    # 戻り値が dict でない時は {"result": 値} に包まれる（差し替えた関数で確かめる）
    def test_run_wraps_non_dict_result(self):
        def fake_target(cpu_percent: int, limit: int):
            return "wrapped"

        with mock.patch.object(wire, "_TARGET", fake_target):
            result = wire.run({"cpu_percent": 1, "limit": 2})
        self.assertEqual(result, {"result": "wrapped"})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_busy_pause_check_op")


if __name__ == "__main__":
    unittest.main()
