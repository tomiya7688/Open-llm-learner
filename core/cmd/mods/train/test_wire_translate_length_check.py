# wire_translate_length_check の試験（unittest）。正常系（上限以内・上限と同じ・上限超過）、必須キー欠落、型違い（bool・文字列・float）、範囲外（neo 側の ValueError）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、float 枠への int の許容、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_translate_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以内なら ok が True で problems が空になることを確かめる","上限と同じ長さは ok になることを確かめる","上限を超えると ok が False で問題が一件になることを確かめる","必須キー（length・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・float）に ValueError になることを確かめる","範囲外（負の長さ・0 の上限）が neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると必須キーの欠落として ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","float 枠に int を渡した時は受け入れることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_translate_length_check as wire


class TestWireTranslateLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限以内なら ok が True で problems が空になる
    def test_run_within_limit_is_ok(self):
        result = wire.run({"length": 5, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限と同じ長さは許容され ok が True になる
    def test_run_equal_to_limit_is_ok(self):
        result = wire.run({"length": 10, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を超えると ok が False になり、問題が一件入る
    def test_run_over_limit_reports_one_problem(self):
        result = wire.run({"length": 11, "limit": 10})
        self.assertEqual(result, {"ok": False, "problems": ["翻訳元が長すぎる"]})

    # 境界: 長さ 0 は下限として許容され、上限 1 とも組み合わせられる
    def test_run_zero_length_is_ok(self):
        result = wire.run({"length": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーの欠落として ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（length）が無い時は ValueError にする
    def test_run_missing_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 10})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": 3})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_is_rejected_for_int_slots(self):
        for params in ({"length": True, "limit": 10}, {"length": 3, "limit": False}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_int_value_raises_value_error(self):
        for bad in ("5", None, [5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"length": bad, "limit": 10})

    # 型が違う時（float）は int 枠として ValueError にする
    def test_run_float_is_rejected_for_int_slots(self):
        with self.assertRaises(ValueError):
            wire.run({"length": 3.0, "limit": 10})

    # 範囲外: 負の長さは neo 側の ValueError がそのまま出る
    def test_run_negative_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": -1, "limit": 10})

    # 範囲外: 上限 0 は neo 側の ValueError がそのまま出る
    def test_run_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": 3, "limit": 0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"length": 1, "limit": 2}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda length, limit: True):
            out = wire.run({"length": 1, "limit": 2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（余分なキーも含めて元のまま）
    def test_run_does_not_modify_params(self):
        params = {"length": 11, "limit": 10, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、neo 側の引数には混ざらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"length": 2, "limit": 3, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # float 枠には int を受け入れる（宣言を差し替えて確かめる。bool は引き続き拒否）
    def test_build_kwargs_accepts_int_for_float_slot(self):
        def target(ratio):
            return {"ratio": ratio}

        with mock.patch.object(wire, "_TARGET", target), mock.patch.dict(
            wire._DECLARED_TYPES, {"ratio": float}
        ):
            self.assertEqual(wire.run({"ratio": 2}), {"ratio": 2})
            with self.assertRaises(ValueError):
                wire.run({"ratio": True})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_translate_length_check_op")


if __name__ == "__main__":
    unittest.main()
