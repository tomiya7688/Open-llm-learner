# wire_chat_voice_speed_check の試験（unittest）。正常系・範囲外（下限・上限ちょうど、下回り、上回り）、必須キー欠落、型違い（str・int・bool・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_voice_speed_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["速さが範囲内の時に ok になることを確かめる","下限ちょうど・上限ちょうどは ok になることを確かめる","範囲外（下回り・上回り）の時に ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（str・int・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_voice_speed_check as wire

# 範囲外の時に返る問題文（neo_chat_voice_speed_check の文言と同じ）
_PROBLEM = "speed は 0.5 以上 2.0 以下である必要があります"


class TestWireChatVoiceSpeedCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 標準の速さ 1.0 は範囲内なので ok になり、problems は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"speed": 1.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限ちょうど 0.5 は許容され ok になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"speed": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限ちょうど 2.0 は許容され ok になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"speed": 2.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限より小さい時は ok が False になり、問題が一件入る
    def test_run_reports_problem_below_range(self):
        result = wire.run({"speed": 0.4})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 上限より大きい時は ok が False になり、問題が一件入る
    def test_run_reports_problem_above_range(self):
        result = wire.run({"speed": 2.1})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 負の値も範囲外として ok が False になる（neo は ValueError にしない）
    def test_run_negative_speed_reports_problem(self):
        result = wire.run({"speed": -1.0})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（speed）が無い時は ValueError にする
    def test_run_missing_speed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"rate": 1.0})

    # 型が違う時（float でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("1.0", None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"speed": bad})

    # int は float の型違いとして ValueError にする（neo も int を拒否する仕様）
    def test_run_int_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed": 1})

    # bool は数値の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"speed": True})
        with self.assertRaises(ValueError):
            wire.run({"speed": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda speed: True):
            result = wire.run({"speed": 1.0})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"speed": 0.4}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_voice_speed_check_op")


if __name__ == "__main__":
    unittest.main()
