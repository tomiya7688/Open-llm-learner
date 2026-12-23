# wire_history_limit_check の試験（unittest）。正常系（上限以内・上限と同数・上限超過）、範囲外（件数が 0 未満、上限が 0）、必須キー欠落、型違い（bool・文字列・小数）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_history_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が上限以内なら ok が True で problems が空になることを確かめる","件数が上限と同数なら ok が True になることを確かめる","件数が上限を超えたら ok が False で「履歴が上限超過」になることを確かめる","件数が 0 未満、または上限が 1 未満なら neo 側の ValueError になることを確かめる","必須キー（count・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_history_limit_check as wire


class TestWireHistoryLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が上限より少なければ ok が True で problems は空
    def test_run_ok_when_count_below_limit(self):
        result = wire.run({"count": 3, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数が上限と同数なら上限内として ok が True
    def test_run_ok_when_count_equals_limit(self):
        result = wire.run({"count": 5, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が上限を超えたら ok が False で「履歴が上限超過」を一件入れる
    def test_run_reports_over_limit(self):
        result = wire.run({"count": 6, "limit": 5})
        self.assertEqual(result, {"ok": False, "problems": ["履歴が上限超過"]})

    # 境界: 件数が 0 で上限が 1 の最小値の組は ok が True
    def test_run_minimum_values_ok(self):
        result = wire.run({"count": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が 0 未満なら neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1, "limit": 5})

    # 範囲外: 上限が 0 なら neo 側の ValueError がそのまま出る
    def test_run_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 0, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 5})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 2})

    # 型が違う時（bool）は、int の部分型でも ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": True, "limit": 5})
        with self.assertRaises(ValueError):
            wire.run({"count": 1, "limit": False})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in ("3", 2.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad, "limit": 5})
                with self.assertRaises(ValueError):
                    wire.run({"count": 1, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count, limit: True):
            out = wire.run({"count": 1, "limit": 2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 6, "limit": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_history_limit_check_op")


if __name__ == "__main__":
    unittest.main()
