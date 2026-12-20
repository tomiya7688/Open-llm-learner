# wire_chat_tokens_per_sec_check の試験（unittest）。正常系（速さが下限以上）・範囲外（下限未満）・境界（下限ちょうど、0 同士）・int と float の混在・必須キー欠落・型違い（str・None・list・bool）・NaN と負の値・params の型違い・非 dict の結果の包み・params が変更されないこと・OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_tokens_per_sec_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["速さが下限以上の時に ok になることを確かめる","速さが下限未満の時に ok が False になり problems に一件入ることを確かめる","下限ちょうどは ok になることを確かめる","0 同士は ok になることを確かめる","int と float の混在は受け付けることを確かめる","負の値と NaN は neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_tokens_per_sec_check as wire


class TestWireChatTokensPerSecCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 速さが下限より大きい時は ok になり、problems は空になる
    def test_run_returns_ok_when_fast_enough(self):
        result = wire.run({"speed": 20.0, "minimum": 10.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 速さが下限未満の時は ok が False になり、「生成が遅い」が一件入る
    def test_run_reports_problem_when_too_slow(self):
        result = wire.run({"speed": 5.0, "minimum": 10.0})
        self.assertEqual(result, {"ok": False, "problems": ["生成が遅い"]})

    # 境界: 下限ちょうどは許容され ok になる
    def test_run_accepts_exact_minimum(self):
        result = wire.run({"speed": 10.0, "minimum": 10.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0 同士は ok になる
    def test_run_accepts_zero_values(self):
        result = wire.run({"speed": 0, "minimum": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # int と float の混在は数値として受け付け、判定は同じ規則になる
    def test_run_accepts_mixed_int_and_float(self):
        self.assertEqual(wire.run({"speed": 10, "minimum": 9.5}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"speed": 9, "minimum": 9.5}), {"ok": False, "problems": ["生成が遅い"]})

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed": -1.0, "minimum": 10.0})
        with self.assertRaises(ValueError):
            wire.run({"speed": 10.0, "minimum": -1.0})

    # 範囲外: NaN は neo 側の ValueError がそのまま出る
    def test_run_nan_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed": float("nan"), "minimum": 10.0})
        with self.assertRaises(ValueError):
            wire.run({"speed": 10.0, "minimum": float("nan")})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（speed）が無い時は ValueError にする
    def test_run_missing_speed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"minimum": 10.0})

    # 必須キー（minimum）が無い時は ValueError にする
    def test_run_missing_minimum_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed": 10.0})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"tokens_per_sec": 10.0, "minimum": 10.0})

    # 型が違う時（数値でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", None, ["a"], {"v": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"speed": bad, "minimum": 10.0})
                with self.assertRaises(ValueError):
                    wire.run({"speed": 10.0, "minimum": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed": True, "minimum": 10.0})
        with self.assertRaises(ValueError):
            wire.run({"speed": 10.0, "minimum": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10.0, 10.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda speed, minimum: True):
            result = wire.run({"speed": 1.0, "minimum": 2.0})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"speed": 5.0, "minimum": 10.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_tokens_per_sec_check_op")


if __name__ == "__main__":
    unittest.main()
