# wire_stop_seq_count_check の試験（unittest）。正常系（範囲内の下限・上限・中央）、範囲外（負・9 以上）、型違い（文字列・float・bool・None）、必須キー欠落、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_stop_seq_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（0・4・8）の時に ok が True で problems が空の dict を返すことを確かめる","範囲外（-1・9）の時に ok が False で problems が 1 件の dict を返すことを確かめる","型が違う時（str・float・bool・None）に ValueError になることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_stop_seq_count_check as wire


class TestWireStopSeqCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 境界（下限）: 件数 0 は適合で、ok が True・problems が空になる
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"count": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界（上限）: 件数 8 は適合で、ok が True・problems が空になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"count": 8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系（中央）: 件数 4 は適合になる
    def test_run_middle_value_is_ok(self):
        result = wire.run({"count": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外（下）: 件数 -1 は ok が False で、問題が 1 件になる
    def test_run_below_range_reports_one_problem(self):
        result = wire.run({"count": -1})
        self.assertEqual(result, {"ok": False, "problems": ["停止列の件数が範囲外"]})

    # 範囲外（上）: 件数 9 は ok が False で、問題が 1 件になる
    def test_run_above_range_reports_one_problem(self):
        result = wire.run({"count": 9})
        self.assertEqual(result, {"ok": False, "problems": ["停止列の件数が範囲外"]})

    # 型違い: count が bool の時は整数として扱わず ValueError にする（True は 1 だが拒否する）
    def test_run_bool_count_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 型違い: count が文字列・float・None の時は ValueError にする
    def test_run_wrong_type_count_raises_value_error(self):
        for bad in ("4", 4.0, None, [4]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 4})

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"count": 4}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: True):
            out = wire.run({"count": 4})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 9}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_stop_seq_count_check_op")


if __name__ == "__main__":
    unittest.main()
