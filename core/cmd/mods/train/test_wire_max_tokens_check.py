# wire_max_tokens_check の試験（unittest）。正常系（範囲内で文脈長以下）、境界（範囲の両端・文脈長との一致）、範囲外（下限・上限・文脈長超過）、必須キー欠落、型違い（bool を含む）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_max_tokens_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内で文脈長以下の時に ok が True で problems が空になることを確かめる","範囲の両端（1 と 131072）が有効になることを確かめる","最大トークン数が範囲外（0 と 131073）の時に problems に入ることを確かめる","最大トークン数が文脈長を超える時に problems に入ることを確かめる","必須キー（max_tokens・context_len）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","context_len が 1 未満の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_max_tokens_check as wire


class TestWireMaxTokensCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内で文脈長以下なら ok が True で problems が空になる
    def test_run_ok_within_range_and_context(self):
        result = wire.run({"max_tokens": 512, "context_len": 4096})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 最大トークン数が文脈長と同じなら超過ではないので ok が True になる
    def test_run_equal_to_context_is_ok(self):
        result = wire.run({"max_tokens": 1000, "context_len": 1000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 範囲の下限 1 は有効である（文脈長も 1 以上で足りる）
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"max_tokens": 1, "context_len": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 範囲の上限 131072 は有効である（文脈長が十分大きい時）
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"max_tokens": 131072, "context_len": 200000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限 0 未満は範囲外の問題として problems に入り ok が False になる
    def test_run_below_min_reports_problem(self):
        result = wire.run({"max_tokens": 0, "context_len": 10})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0", result["problems"][0])

    # 範囲外: 上限 131072 を超えると範囲外の問題として problems に入る
    def test_run_above_max_reports_problem(self):
        result = wire.run({"max_tokens": 131073, "context_len": 200000})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("131073", result["problems"][0])

    # 範囲外かつ文脈長超過: 両方の問題が順に二件入る
    def test_run_out_of_range_and_over_context_reports_two(self):
        result = wire.run({"max_tokens": 131073, "context_len": 10})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 範囲内だが文脈長を超える時は超過の問題が一件入る
    def test_run_over_context_reports_problem(self):
        result = wire.run({"max_tokens": 2000, "context_len": 1500})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("文脈長", result["problems"][0])

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（max_tokens）が無い時は ValueError にする
    def test_run_missing_max_tokens_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"context_len": 100})

    # 必須キー（context_len）が無い時は ValueError にする
    def test_run_missing_context_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_tokens": 100})

    # 型が違う時（bool・float・str）は ValueError にする（bool は int として扱わない）
    def test_run_wrong_types_raise_value_error(self):
        bad_values = (True, 1.5, "100", None)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"max_tokens": bad, "context_len": 100})
                with self.assertRaises(ValueError):
                    wire.run({"max_tokens": 100, "context_len": bad})

    # context_len が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_context_len_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_tokens": 10, "context_len": 0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"max_tokens": 1, "context_len": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda max_tokens, context_len: True):
            out = wire.run({"max_tokens": 1, "context_len": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"max_tokens": 5000, "context_len": 1000}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_max_tokens_check_op")


if __name__ == "__main__":
    unittest.main()
