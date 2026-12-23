# wire_zip_name_check の試験（unittest）。正常系（zip の名前・大文字の拡張子）、範囲外（拡張子違い・空や空白のみの名前・拡張子だけの名前）、必須キー欠落、型違い（str 以外・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_zip_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["名前が .zip で終わる時に ok が True で問題の一覧が空になることを確かめる","拡張子の大文字小文字を問わないことを確かめる","拡張子が違う時に ok が False で問題が一件になることを確かめる","空や空白のみの名前の時に、拡張子を見ずに空の問題を返すことを確かめる","params を省略した時と name が無い時に ValueError になることを確かめる","name が str 以外（bool を含む）の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_zip_name_check as wire


class TestWireZipNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: .zip で終わる名前は ok が True で、問題の一覧は空になる
    def test_run_accepts_zip_name(self):
        result = wire.run({"name": "data.zip"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 拡張子は大文字でも zip として扱われる
    def test_run_accepts_uppercase_extension(self):
        result = wire.run({"name": "DATA.ZIP"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 拡張子が zip でなければ ok が False で、問題が一件になる
    def test_run_rejects_non_zip_extension(self):
        result = wire.run({"name": "data.tar.gz"})
        self.assertEqual(result, {"ok": False, "problems": ["拡張子が .zip ではありません"]})

    # 境界: 拡張子の前に文字が無い「.zip」だけの名前は zip として ok が True になる
    def test_run_dot_zip_only_is_accepted(self):
        result = wire.run({"name": ".zip"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 「zip」だけで「.」が無い名前は拡張子が無いので ok が False になる
    def test_run_name_without_dot_is_rejected(self):
        result = wire.run({"name": "zip"})
        self.assertEqual(result, {"ok": False, "problems": ["拡張子が .zip ではありません"]})

    # 範囲外: 空文字や空白のみの名前は、拡張子を見ずに「ファイル名が空です」だけを返す
    def test_run_blank_name_reports_empty_only(self):
        for bad in ("", "   ", "\t"):
            with self.subTest(bad=bad):
                result = wire.run({"name": bad})
                self.assertEqual(result, {"ok": False, "problems": ["ファイル名が空です"]})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "a.zip"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, ["a.zip"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（name が bool）は str ではないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a.zip"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "a.zip"})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時は包まずにそのまま返す
    def test_run_returns_dict_result_unwrapped(self):
        with mock.patch.object(wire, "_TARGET", lambda name: {"ok": True, "problems": []}):
            out = wire.run({"name": "a.zip"})
        self.assertEqual(out, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "data.tar.gz"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_zip_name_check_op")


if __name__ == "__main__":
    unittest.main()
