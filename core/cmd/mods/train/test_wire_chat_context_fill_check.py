# wire_chat_context_fill_check の試験（unittest）。正常系、範囲外、必須キー欠落、型違い、params の型違い、非 dict の戻り値、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_context_fill_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な比率と上限で ok が返ることを確かめる","上限を超える時に problems が入ることを確かめる","範囲外と NaN で ValueError になることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時（int や bool を含む）に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","関数が dict 以外を返す時に {\"result\": 値} に包まれることを確かめる","params が変更されないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import math
import unittest
from unittest import mock

import wire_chat_context_fill_check as wire


# 関数が dict 以外を返す時の試験に使う偽の関数（型ヒントは本物と同じ形にする）
def _returns_bool(ratio: float, cap: float) -> bool:
    return ratio <= cap


class TestWireChatContextFillCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 使用割合が上限以下なら ok になり、problems は空
    def test_run_returns_ok_when_ratio_within_cap(self):
        result = wire.run({"ratio": 0.5, "cap": 0.8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 使用割合が上限と同じなら ok になる（境界値）
    def test_run_returns_ok_when_ratio_equals_cap(self):
        result = wire.run({"ratio": 0.8, "cap": 0.8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 使用割合が上限を超えると ok が False で、problems に一件入る
    def test_run_reports_problem_when_ratio_exceeds_cap(self):
        result = wire.run({"ratio": 0.9, "cap": 0.8})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["文脈がほぼ満杯"])

    # 範囲外: 比率が 0 から 1 の外、または上限が範囲外なら ValueError にする
    def test_run_out_of_range_raises_value_error(self):
        bad_inputs = [
            {"ratio": -0.1, "cap": 0.5},
            {"ratio": 1.1, "cap": 0.5},
            {"ratio": 0.5, "cap": -0.1},
            {"ratio": 0.5, "cap": 1.5},
        ]
        for bad in bad_inputs:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # 範囲外: NaN は ValueError にする
    def test_run_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ratio": math.nan, "cap": 0.5})
        with self.assertRaises(ValueError):
            wire.run({"ratio": 0.5, "cap": math.nan})

    # 必須キー（ratio と cap）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})
        with self.assertRaises(ValueError):
            wire.run({"ratio": 0.5})
        with self.assertRaises(ValueError):
            wire.run({"cap": 0.5})

    # 型が違う時（float でない値。int と bool を含む）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        bad_values = [None, 1, 0, True, "0.5", b"0.5", [0.5]]
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ratio": bad, "cap": 0.5})
                with self.assertRaises(ValueError):
                    wire.run({"ratio": 0.5, "cap": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5, 0.8])

    # 戻り値が dict 以外の時は {"result": 値} に包む
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", _returns_bool):
            self.assertEqual(wire.run({"ratio": 0.5, "cap": 0.8}), {"result": True})
            self.assertEqual(wire.run({"ratio": 0.9, "cap": 0.8}), {"result": False})

    # params は変更されない（キーも値も前後で同じ）
    def test_run_does_not_modify_params(self):
        params = {"ratio": 0.5, "cap": 0.8}
        wire.run(params)
        self.assertEqual(params, {"ratio": 0.5, "cap": 0.8})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_context_fill_check_op")


if __name__ == "__main__":
    unittest.main()
