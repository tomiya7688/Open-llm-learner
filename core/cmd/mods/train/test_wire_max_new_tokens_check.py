# wire_max_new_tokens_check の試験（unittest）。正常系（上限以下・上限ちょうど・上限超過）、範囲外（0 以下）、必須キー欠落、型違い（bool・float・文字列・None）、params の型違い（list・None・省略）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_max_new_tokens_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["生成長が上限以下の時に ok が True になることを確かめる","生成長が上限ちょうどの時に ok が True になることを確かめる","生成長が上限を超える時に ok が False と問題の一覧になることを確かめる","値が 0 以下の時に neo 側の ValueError になることを確かめる","必須キー（max_new_tokens・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・float・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_max_new_tokens_check as wire


class TestWireMaxNewTokensCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 生成長が上限より小さければ ok が True で問題の一覧は空になる
    def test_run_ok_when_below_limit(self):
        result = wire.run({"max_new_tokens": 10, "limit": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 生成長が上限ちょうどなら ok が True になる
    def test_run_ok_when_equal_to_limit(self):
        result = wire.run({"max_new_tokens": 50, "limit": 50})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 生成長が上限を超えると ok が False になり、問題の説明が一件入る
    def test_run_not_ok_when_over_limit(self):
        result = wire.run({"max_new_tokens": 51, "limit": 50})
        self.assertEqual(result, {"ok": False, "problems": ["生成長が上限超過"]})

    # 境界: 下限ちょうど（1 と 1）は正しく判定される
    def test_run_minimum_values_are_accepted(self):
        result = wire.run({"max_new_tokens": 1, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 生成長が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_max_new_tokens_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_new_tokens": 0, "limit": 10})

    # 範囲外: 上限が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_new_tokens": 1, "limit": -5})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（max_new_tokens）が無い時は ValueError にする
    def test_run_missing_max_new_tokens_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 10})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_new_tokens": 5})

    # 型が違う時（bool）は整数として扱わず ValueError にする
    def test_run_bool_values_raise_value_error(self):
        for params in (
            {"max_new_tokens": True, "limit": 10},
            {"max_new_tokens": 5, "limit": False},
        ):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（float・文字列・None）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in (5.0, "5", None, [5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"max_new_tokens": bad, "limit": 10})
                with self.assertRaises(ValueError):
                    wire.run({"max_new_tokens": 5, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"max_new_tokens": 1, "limit": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda max_new_tokens, limit: True):
            out = wire.run({"max_new_tokens": 1, "limit": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"max_new_tokens": 60, "limit": 50}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーがあっても無視され、必要な引数だけで判定される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"max_new_tokens": 1, "limit": 2, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_max_new_tokens_check_op")


if __name__ == "__main__":
    unittest.main()
