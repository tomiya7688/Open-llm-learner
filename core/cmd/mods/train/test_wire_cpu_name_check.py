# wire_cpu_name_check の試験（unittest）。正常系（名前が妥当・コア数の境界）、問題の一覧（空・文字数超過）、範囲外のコア数、必須キー欠落（cores・name）、型違い（float・bool・str）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_cpu_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["妥当な名前とコア数で ok が True になることを確かめる","コア数の下限と上限を確かめる","範囲外のコア数で neo 側の ValueError になることを確かめる","空や空白のみの名前で problems に説明が入ることを確かめる","120 文字を超える名前で problems に説明が入ることを確かめる","必須キー（cores・name）が無い時に ValueError になることを確かめる","型が違う時（float・bool・str の cores、非 str の name）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_cpu_name_check as wire


class TestWireCpuNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 妥当なコア数と名前なら ok が True で problems が空の dict を返す
    def test_run_returns_ok_for_valid_input(self):
        result = wire.run({"cores": 8, "name": "Ryzen 7"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: コア数の下限 1 と上限 512 は範囲内として通る
    def test_run_accepts_core_bounds(self):
        for cores in (1, 512):
            with self.subTest(cores=cores):
                result = wire.run({"cores": cores, "name": "CPU"})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: コア数が 0 や 513 の時は neo 側の ValueError がそのまま出る
    def test_run_out_of_range_cores_raises_value_error(self):
        for cores in (0, -1, 513):
            with self.subTest(cores=cores):
                with self.assertRaises(ValueError):
                    wire.run({"cores": cores, "name": "CPU"})

    # 範囲外: 名前が空や空白のみの時は problems に説明が入り ok が False になる
    def test_run_empty_name_is_reported_as_problem(self):
        for bad in ("", "   "):
            with self.subTest(bad=bad):
                result = wire.run({"cores": 4, "name": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["名前が空です"])

    # 範囲外: 名前が 120 文字を超える時は文字数の説明が problems に入る
    def test_run_too_long_name_is_reported_as_problem(self):
        result = wire.run({"cores": 4, "name": "a" * 121})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["名前は 120 文字以下にしてください（現在 121 文字）"],
        )

    # 境界: 名前が 120 文字ちょうどは問題にならない
    def test_run_name_at_max_length_is_ok(self):
        result = wire.run({"cores": 4, "name": "a" * 120})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、cores が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（cores）が無い時は ValueError にする
    def test_run_missing_cores_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": "CPU"})

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cores": 4})

    # 型が違う時（cores が int でない）は ValueError にする
    def test_run_non_int_cores_raises_value_error(self):
        for bad in (4.0, "4", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"cores": bad, "name": "CPU"})

    # 型が違う時（cores が bool）は int の型違いとして ValueError にする
    def test_run_bool_cores_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"cores": bad, "name": "CPU"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (123, None, ["CPU"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"cores": 4, "name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"cores": 4, "name": "CPU"}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda cores, name: ["ok"]):
            out = wire.run({"cores": 4, "name": "CPU"})
        self.assertEqual(out, {"result": ["ok"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"cores": 4, "name": "  "}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_cpu_name_check_op")


if __name__ == "__main__":
    unittest.main()
