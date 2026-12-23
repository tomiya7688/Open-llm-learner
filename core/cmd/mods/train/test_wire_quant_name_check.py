# wire_quant_name_check の試験（unittest）。正常系（許可名・完全一致）、範囲外（未対応名・空文字・空白や小文字の混入）、必須キー欠落、型違い（name が str でない、bool を含む）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_quant_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された量子化名で ok が True・problems が空になることを確かめる","許可一覧の全ての名前が通ることを確かめる","未対応の名前で ok が False になり、理由が一件入ることを確かめる","空文字で ok が False になることを確かめる","前後の空白や小文字化された名前は補正されず、未対応になることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","name が str でない時（数値・None・bool・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると name が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_quant_name_check as wire
from neo_quant_name_check import ALLOWED_QUANT_NAMES


class TestWireQuantNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された量子化名なら ok が True で problems が空になる
    def test_run_returns_ok_for_allowed_name(self):
        result = wire.run({"name": "Q4_K_M"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 許可一覧の全ての名前が ok になる
    def test_run_accepts_every_allowed_name(self):
        for name in ALLOWED_QUANT_NAMES:
            with self.subTest(name=name):
                self.assertEqual(wire.run({"name": name}), {"ok": True, "problems": []})

    # 範囲外: 未対応の名前は ok が False になり、理由が一件入る
    def test_run_rejects_unknown_name_with_one_problem(self):
        result = wire.run({"name": "Q2_K"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("Q2_K", result["problems"][0])

    # 範囲外: 空文字は ok が False になり、空の理由が入る
    def test_run_rejects_empty_name(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["量子化名が空です"]})

    # 範囲外: 小文字化された名前は補正されず、未対応になる
    def test_run_does_not_normalize_lowercase(self):
        result = wire.run({"name": "q4_k_m"})
        self.assertFalse(result["ok"])

    # 範囲外: 前後に空白を含む名前は補正されず、未対応になる
    def test_run_does_not_strip_whitespace(self):
        for bad in (" Q8_0", "Q8_0 ", "F16\n"):
            with self.subTest(bad=bad):
                self.assertFalse(wire.run({"name": bad})["ok"])

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "F16"})

    # 型が違う時（name が str でない）は ValueError にする（数値・None・list を含む）
    def test_run_non_str_name_raises_value_error(self):
        for bad in (4, 1.5, None, ["F16"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str の型違いとして ValueError にする
    def test_run_bool_name_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["F16"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 余分なキーは無視され、name だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"name": "F32", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "F16"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "Q8_0"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_quant_name_check_op")


if __name__ == "__main__":
    unittest.main()
