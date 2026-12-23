# wire_notify_quota_check の試験（unittest）。正常系（上限未満の ok）、境界（上限ちょうど・上限超え）、範囲外（負の通知数、1 未満の上限）、必須キー欠落、型違い（bool・文字列・小数）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_notify_quota_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["通知数が上限未満の時に ok が True で problems が空になることを確かめる","通知数が上限ちょうどの時に ok が False で「通知の上限」を含むことを確かめる","通知数が上限を超える時に ok が False になることを確かめる","範囲外（通知数が負、上限が 1 未満）の時に neo 側の ValueError になることを確かめる","必須キー（sent_today・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_notify_quota_check as wire


class TestWireNotifyQuotaCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 通知数が上限未満なら ok が True で problems が空になる
    def test_run_ok_when_below_limit(self):
        result = wire.run({"sent_today": 4, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 通知数が 0 で上限が 1 の時は ok が True になる
    def test_run_ok_at_zero_sent(self):
        result = wire.run({"sent_today": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 通知数が上限ちょうどの時は上限に達したとして ok が False になる
    def test_run_not_ok_when_equal_to_limit(self):
        result = wire.run({"sent_today": 5, "limit": 5})
        self.assertEqual(result, {"ok": False, "problems": ["通知の上限"]})

    # 範囲外: 通知数が上限を超える時も ok が False になる
    def test_run_not_ok_when_over_limit(self):
        result = wire.run({"sent_today": 9, "limit": 3})
        self.assertEqual(result, {"ok": False, "problems": ["通知の上限"]})

    # 範囲外: 通知数が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_sent_today_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"sent_today": -1, "limit": 3})

    # 範囲外: 上限が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"sent_today": 0, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（sent_today・limit）が無い時は ValueError にする
    def test_run_missing_keys_raises_value_error(self):
        for bad in ({"limit": 3}, {"sent_today": 1}, {"other": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in ({"sent_today": True, "limit": 3}, {"sent_today": 1, "limit": False}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # 型が違う時（文字列・小数）は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in ({"sent_today": "1", "limit": 3}, {"sent_today": 1, "limit": 2.0}, {"sent_today": None, "limit": 3}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1, 3])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda sent_today, limit: True):
            out = wire.run({"sent_today": 1, "limit": 3})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、必須の 2 つだけで判定される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"sent_today": 1, "limit": 3, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"sent_today": 5, "limit": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_notify_quota_check_op")


if __name__ == "__main__":
    unittest.main()
