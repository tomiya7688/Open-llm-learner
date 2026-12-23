# wire_split_ratio_check の試験（unittest）。正常系（合計 1.0 の ok）、範囲外（合計のずれ）、境界（int の受け入れ・許容誤差内）、bool と文字列などの型違い、必須キー欠落、負・非有限の値、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_split_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合計が 1.0 の時に ok が True と problems の空の一覧になることを確かめる","合計が 1.0 からずれる時に ok が False で一件の問題になることを確かめる","int の割合が float の枠に通ることを確かめる","bool と文字列と None が型違いで ValueError になることを確かめる","必須キー（train・valid・test）が無い時に ValueError になることを確かめる","負や非有限の割合が neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_split_ratio_check as wire


class TestWireSplitRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 合計が 1.0 なら ok が True で problems は空の一覧になる
    def test_run_returns_ok_when_total_is_one(self):
        result = wire.run({"train": 0.8, "valid": 0.1, "test": 0.1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 合計が 1.0 からずれると ok が False になり、問題が一件になる
    def test_run_reports_problem_when_total_is_off(self):
        result = wire.run({"train": 0.5, "valid": 0.1, "test": 0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0.700000", result["problems"][0])

    # 境界: 合計が 1.0 から 1e-6 以内のずれなら ok になる
    def test_run_accepts_tolerance_boundary(self):
        result = wire.run({"train": 0.8, "valid": 0.1, "test": 0.1 + 5e-7})
        self.assertTrue(result["ok"])

    # 境界: 合計のずれが 1e-6 を超えると ok が False になる
    def test_run_rejects_just_outside_tolerance(self):
        result = wire.run({"train": 0.8, "valid": 0.1, "test": 0.1 + 2e-6})
        self.assertFalse(result["ok"])

    # 境界: int の割合は float の枠に通り、1 と 0 の組み合わせで ok になる
    def test_run_accepts_int_slots(self):
        result = wire.run({"train": 1, "valid": 0, "test": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型違い: bool は数値として扱わず ValueError にする
    def test_run_bool_slot_raises_value_error(self):
        for key in ("train", "valid", "test"):
            params = {"train": 0.8, "valid": 0.1, "test": 0.1}
            params[key] = True
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型違い: 文字列や None は ValueError にする
    def test_run_non_numeric_slot_raises_value_error(self):
        for bad in ("0.8", None, [0.8]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"train": bad, "valid": 0.1, "test": 0.1})

    # 必須キー: どれか一つでも無ければ ValueError にする
    def test_run_missing_key_raises_value_error(self):
        for key in ("train", "valid", "test"):
            params = {"train": 0.8, "valid": 0.1, "test": 0.1}
            del params[key]
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 範囲外: 負の割合は neo 側の ValueError がそのまま出る
    def test_run_negative_slot_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"train": -0.1, "valid": 0.6, "test": 0.5})

    # 範囲外: 非有限（nan・inf）の割合は neo 側の ValueError がそのまま出る
    def test_run_non_finite_slot_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"train": bad, "valid": 0.1, "test": 0.1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.8, 0.1, 0.1])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda train, valid, test: [1, 2]):
            out = wire.run({"train": 0.8, "valid": 0.1, "test": 0.1})
        self.assertEqual(out, {"result": [1, 2]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"train": 0.5, "valid": 0.1, "test": 0.1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_split_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
