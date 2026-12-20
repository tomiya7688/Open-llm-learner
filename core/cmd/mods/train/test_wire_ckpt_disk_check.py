# wire_ckpt_disk_check の試験（unittest）。正常系（収まる・ちょうど収まる・0 と整数の値）、範囲外（負の値・count が 1 未満・非有限）、必須キー欠落（省略・キー名違いを含む）、型違い（str・None・list・小数の count・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_ckpt_disk_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["容量が空きに収まる時に ok になることを確かめる","容量が空きを超えた時に ok が False になり problems に一件入ることを確かめる","ちょうど収まる時は ok になることを確かめる","0 と整数の値は ok として受け付けることを確かめる","負の値・count が 1 未満・非有限の値は neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_ckpt_disk_check as wire


class TestWireCkptDiskCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 容量 × 件数 が空き以下なら ok になり、problems は空になる
    def test_run_returns_ok_when_fits(self):
        result = wire.run({"size_gb": 1.0, "count": 2, "free_gb": 10.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 合計が空きを超えた時は ok が False になり、不足を書いた一件が入る
    def test_run_reports_problem_when_over_capacity(self):
        result = wire.run({"size_gb": 5.0, "count": 3, "free_gb": 10.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("15.000GB", result["problems"][0])

    # 境界: 合計が空きとちょうど同じなら収まるので ok になる
    def test_run_accepts_exact_capacity(self):
        result = wire.run({"size_gb": 2.5, "count": 4, "free_gb": 10.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: size_gb が 0 なら件数によらず収まるので ok になる
    def test_run_accepts_zero_size(self):
        result = wire.run({"size_gb": 0.0, "count": 1, "free_gb": 0.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 整数の size_gb と free_gb は型ヒントが float でも数値として受け付け、ok になる
    def test_run_accepts_int_size_and_free(self):
        result = wire.run({"size_gb": 2, "count": 3, "free_gb": 6})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 負の size_gb や free_gb は neo 側の ValueError がそのまま出る
    def test_run_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_gb": -1.0, "count": 1, "free_gb": 10.0})
        with self.assertRaises(ValueError):
            wire.run({"size_gb": 1.0, "count": 1, "free_gb": -1.0})

    # 範囲外: count が 1 未満の時は neo 側の ValueError になる
    def test_run_count_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_gb": 1.0, "count": 0, "free_gb": 10.0})
        with self.assertRaises(ValueError):
            wire.run({"size_gb": 1.0, "count": -2, "free_gb": 10.0})

    # 範囲外: 無限大や NaN は有限でないので neo 側の ValueError になる
    def test_run_non_finite_values_raise_value_error(self):
        for bad in (float("inf"), float("nan")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"size_gb": bad, "count": 1, "free_gb": 10.0})
                with self.assertRaises(ValueError):
                    wire.run({"size_gb": 1.0, "count": 1, "free_gb": bad})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 空の dict の時も必須キーが無いので ValueError になる
    def test_run_empty_dict_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キー（size_gb）が無い時は ValueError にする
    def test_run_missing_size_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 2, "free_gb": 10.0})

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_gb": 1.0, "free_gb": 10.0})

    # 必須キー（free_gb）が無い時は ValueError にする
    def test_run_missing_free_gb_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_gb": 1.0, "count": 2})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size": 1.0, "count": 2, "free_gb": 10.0})

    # 型が違う時（数値や int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("1.0", None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"size_gb": bad, "count": 2, "free_gb": 10.0})
                with self.assertRaises(ValueError):
                    wire.run({"size_gb": 1.0, "count": bad, "free_gb": 10.0})
                with self.assertRaises(ValueError):
                    wire.run({"size_gb": 1.0, "count": 2, "free_gb": bad})

    # count は int のみ。小数や文字列は型違いとして ValueError にする
    def test_run_non_int_count_raises_value_error(self):
        for bad in (1.5, 2.0, "2"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"size_gb": 1.0, "count": bad, "free_gb": 10.0})

    # bool は int の部分型だが、型違いとして ValueError にする（どの引数でも同じ）
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_gb": True, "count": 2, "free_gb": 10.0})
        with self.assertRaises(ValueError):
            wire.run({"size_gb": 1.0, "count": True, "free_gb": 10.0})
        with self.assertRaises(ValueError):
            wire.run({"size_gb": 1.0, "count": 2, "free_gb": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0, 2, 10.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda size_gb, count, free_gb: "ng"):
            result = wire.run({"size_gb": 1.0, "count": 1, "free_gb": 1.0})
        self.assertEqual(result, {"result": "ng"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"size_gb": 5.0, "count": 3, "free_gb": 10.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_ckpt_disk_check_op")


if __name__ == "__main__":
    unittest.main()
