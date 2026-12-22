# wire_gpu_index_check の試験（unittest）。正常系（範囲内の番号）、範囲外（problems あり）、境界（0 と 15）、必須キー欠落、型違い（bool・文字列・float・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_gpu_index_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の番号で ok が True になることを確かめる","範囲外の番号で problems が一件になることを確かめる","0 と 15 の境界が有効になることを確かめる","-1 と 16 の境界が範囲外になることを確かめる","index が無い時に ValueError になることを確かめる","index が bool・文字列・float・None の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_gpu_index_check as wire


class TestWireGpuIndexCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の番号（3）なら ok が True で problems は空
    def test_run_valid_index_is_ok(self):
        result = wire.run({"index": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0 は有効な番号
    def test_run_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"index": 0}), {"ok": True, "problems": []})

    # 境界: 上限 15 は有効な番号
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"index": 15}), {"ok": True, "problems": []})

    # 範囲外: 下限の一つ下（-1）は問題が一件になる
    def test_run_below_range_reports_one_problem(self):
        result = wire.run({"index": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限の一つ上（16）は問題が一件になる
    def test_run_above_range_reports_one_problem(self):
        result = wire.run({"index": 16})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外の問題文には、範囲外の値そのものが含まれる
    def test_run_problem_text_contains_value(self):
        result = wire.run({"index": 99})
        self.assertIn("99", result["problems"][0])

    # 省略: params を省略すると空の dict とみなされ、index が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（index）が無い時は ValueError にする
    def test_run_missing_index_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 型違い: bool は int として扱わず ValueError にする（True を 1 番として扱わない）
    def test_run_bool_index_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"index": bad})

    # 型違い: 文字列・float・None は ValueError にする
    def test_run_wrong_type_index_raises_value_error(self):
        for bad in ("1", 1.0, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"index": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"index": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda index: True):
            out = wire.run({"index": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"index": 20}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_gpu_index_check_op")


if __name__ == "__main__":
    unittest.main()
