# wire_agent_trace_count_check の試験（unittest）。正常系・範囲外（下限未満・上限超過）・境界（0 と 10000）、必須キー欠落、型違い（str・float・None・list・bool）、params の型違い（list・None・str）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_agent_trace_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が範囲内の時に ok になることを確かめる","件数が 0 と 10000 の境界は ok になることを確かめる","件数が 0 未満または 10000 超の時に ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略と空の dict を含む）に ValueError になることを確かめる","キー名が違う時に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list・None・str の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_agent_trace_count_check as wire


class TestWireAgentTraceCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が範囲内の時は ok になり、problems は空になる
    def test_run_returns_ok_for_normal_count(self):
        result = wire.run({"count": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0 は許容され ok になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"count": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 10000 は許容され ok になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"count": 10000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限未満（-1）は ok が False になり、「0 未満」の文言が一件入る
    def test_run_reports_problem_below_range(self):
        result = wire.run({"count": -1})
        self.assertEqual(result, {"ok": False, "problems": ["記録の件数が 0 未満です"]})

    # 範囲外: 上限超過（10001）は ok が False になり、「10000 件を超えて」の文言が一件入る
    def test_run_reports_problem_above_range(self):
        result = wire.run({"count": 10001})
        self.assertEqual(result, {"ok": False, "problems": ["記録の件数が 10000 件を超えています"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い空の dict は ValueError にする
    def test_run_empty_dict_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"counts": 5})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("5", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": True})
        with self.assertRaises(ValueError):
            wire.run({"count": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # params が str の時も dict ではないので TypeError にする
    def test_run_str_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run("count")

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: True):
            result = wire.run({"count": 1})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない（範囲外の入力でも確かめる）
    def test_run_does_not_modify_params(self):
        params = {"count": 10001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_trace_count_check_op")


if __name__ == "__main__":
    unittest.main()
