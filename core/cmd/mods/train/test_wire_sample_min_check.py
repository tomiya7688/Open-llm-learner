# wire_sample_min_check の試験（unittest）。正常系（件数が十分・ちょうど最小）、範囲外（件数不足）、境界（件数 0、最小 1）、異常系（負の件数、最小 0）、必須キー欠落、型違い（bool・文字列・浮動小数）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_sample_min_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が最小以上の時に ok が True で problems が空になることを確かめる","件数が最小に届かない時に ok が False で problems が一件になることを確かめる","件数が最小とちょうど同じ時に ok が True になることを確かめる","件数が 0 で最小が 1 の時に ok が False になることを確かめる","件数が負の時と最小が 0 の時に neo 側の ValueError になることを確かめる","必須キー（count・minimum）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・浮動小数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_sample_min_check as wire


class TestWireSampleMinCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が最小より多ければ ok が True で problems は空になる
    def test_run_ok_when_count_above_minimum(self):
        result = wire.run({"count": 5, "minimum": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数がちょうど最小と同じなら ok が True になる
    def test_run_ok_when_count_equals_minimum(self):
        result = wire.run({"count": 3, "minimum": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が最小に届かなければ ok が False で問題は一件になる
    def test_run_not_ok_when_count_below_minimum(self):
        result = wire.run({"count": 2, "minimum": 3})
        self.assertEqual(result, {"ok": False, "problems": ["件数が最小に届かない"]})

    # 境界: 件数が 0 で最小が 1 の時は ok が False になる
    def test_run_zero_count_with_minimum_one_is_not_ok(self):
        result = wire.run({"count": 0, "minimum": 1})
        self.assertEqual(result, {"ok": False, "problems": ["件数が最小に届かない"]})

    # 異常系: 件数が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1, "minimum": 1})

    # 異常系: 最小が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_minimum_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 1, "minimum": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count・minimum）が無い時は ValueError にする
    def test_run_missing_keys_raises_value_error(self):
        for params in ({"minimum": 1}, {"count": 1}, {"other": 1}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型違い: bool は整数として扱わず ValueError にする
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": True, "minimum": 1})
        with self.assertRaises(ValueError):
            wire.run({"count": 1, "minimum": False})

    # 型違い: 文字列や浮動小数の値は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in ("3", 2.0, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad, "minimum": 1})
                with self.assertRaises(ValueError):
                    wire.run({"count": 1, "minimum": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"count": 1, "minimum": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count, minimum: True):
            out = wire.run({"count": 1, "minimum": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 2, "minimum": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_sample_min_check_op")


if __name__ == "__main__":
    unittest.main()
