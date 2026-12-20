# wire_chat_share_expiry_check の試験（unittest）。正常系・範囲外（下限・上限ちょうど、下限未満、上限超過、負の値）、必須キー欠落、型違い（str・float・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_share_expiry_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["期限日数が 1 以上 30 以下の時に ok になることを確かめる","下限ちょうど（1）と上限ちょうど（30）は ok になることを確かめる","下限未満（0）と上限超過（31）の時に ok が False になり problems に一件入ることを確かめる","負の値は範囲外として problems に入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_share_expiry_check as wire

# neo 側が problems に入れる範囲外の理由（試験の期待値として使う）
_RANGE_PROBLEM = "days は 1 以上 30 以下である必要があります"


class TestWireChatShareExpiryCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 期限日数が範囲内（10 日）の時は ok になり、problems は空になる
    def test_run_returns_ok_when_in_range(self):
        result = wire.run({"days": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限ちょうど（1 日）は許容され ok になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"days": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限ちょうど（30 日）は許容され ok になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"days": 30})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限未満（0 日）は ok が False になり、範囲の理由が一件入る
    def test_run_reports_problem_below_range(self):
        result = wire.run({"days": 0})
        self.assertEqual(result, {"ok": False, "problems": [_RANGE_PROBLEM]})

    # 範囲外: 上限超過（31 日）は ok が False になり、範囲の理由が一件入る
    def test_run_reports_problem_above_range(self):
        result = wire.run({"days": 31})
        self.assertEqual(result, {"ok": False, "problems": [_RANGE_PROBLEM]})

    # 範囲外: 負の値（-5 日）は範囲外として problems に入り、例外にはならない
    def test_run_negative_value_is_reported_as_problem(self):
        result = wire.run({"days": -5})
        self.assertEqual(result, {"ok": False, "problems": [_RANGE_PROBLEM]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（days）が無い時は ValueError にする
    def test_run_missing_days_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"day": 10})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"days": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"days": True})
        with self.assertRaises(ValueError):
            wire.run({"days": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda days: True):
            result = wire.run({"days": 1})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"days": 31}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_share_expiry_check_op")


if __name__ == "__main__":
    unittest.main()
