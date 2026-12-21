# wire_data_seed_check の試験（unittest）。正常系（範囲内）、境界（0 と 2^32 − 1）、範囲外（負数と 2^32）、必須キー欠落、型違い（bool・float・str・None）、params の型違い（list・None）、非 dict の結果の包み、余分なキーの無視、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_seed_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の種で ok が True と空の problems になることを確かめる","0 と 2^32 − 1 の境界が範囲内になることを確かめる","負数と 2^32 が範囲外として ok が False と一件の問題になることを確かめる","seed キーが無い時に ValueError になることを確かめる","bool・float・str・None の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーが無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_seed_check as wire

# 分け方の種の上限（2^32 − 1）
_MAX = 2**32 - 1


class TestWireDataSeedCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の種（42）は ok が True で問題の一覧が空になる
    def test_run_in_range_seed_is_ok(self):
        result = wire.run({"seed": 42})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限の 0 は範囲内として ok が True になる
    def test_run_zero_seed_is_ok(self):
        result = wire.run({"seed": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限の 2^32 − 1 は範囲内として ok が True になる
    def test_run_max_seed_is_ok(self):
        result = wire.run({"seed": _MAX})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を一つ超える 2^32 は ok が False で問題が一件になる
    def test_run_seed_above_max_is_not_ok(self):
        result = wire.run({"seed": _MAX + 1})
        self.assertEqual(result, {"ok": False, "problems": ["種が 0 以上 2^32 − 1 以下ではない"]})

    # 範囲外: 負数の種は ok が False で問題が一件になる
    def test_run_negative_seed_is_not_ok(self):
        result = wire.run({"seed": -1})
        self.assertEqual(result, {"ok": False, "problems": ["種が 0 以上 2^32 − 1 以下ではない"]})

    # 必須キー（seed）が無い時は ValueError にする（省略は空の dict として扱われる）
    def test_run_missing_seed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 省略: params を省略すると空の dict とみなされ、seed が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（bool）は整数として扱わず ValueError にする
    def test_run_bool_seed_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seed": bad})

    # 型が違う時（float・str・None）は ValueError にする
    def test_run_non_int_seed_raises_value_error(self):
        for bad in (1.0, "1", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seed": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"seed": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda seed: True):
            out = wire.run({"seed": 1})
        self.assertEqual(out, {"result": True})

    # 余分なキーは引数の名前と合わないため無視され、seed だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"seed": 7, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"seed": _MAX + 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_seed_check_op")


if __name__ == "__main__":
    unittest.main()
