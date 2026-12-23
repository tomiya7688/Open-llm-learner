# wire_text_ext_check の試験（unittest）。対応する拡張子（5 種すべて）、未対応・空文字・大文字の扱い、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_text_ext_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応する 5 種の拡張子が ok になることを確かめる","未対応の拡張子が problems「未対応の形式」の ok False になることを確かめる","空文字と大文字の拡張子が未対応になることを確かめる","params が省略された時に ext の欠落で ValueError になることを確かめる","ext が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_text_ext_check as wire


class TestWireTextExtCheck(unittest.TestCase):
    # {"責務":"run の正常系・未対応・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応する 5 種の拡張子はすべて ok が True で problems が空になる
    def test_run_accepts_each_supported_extension(self):
        for ext in ("txt", "md", "csv", "jsonl", "json"):
            with self.subTest(ext=ext):
                result = wire.run({"ext": ext})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 対応しない拡張子は ok が False で「未対応の形式」の一件になる
    def test_run_rejects_unsupported_extension(self):
        result = wire.run({"ext": "pdf"})
        self.assertEqual(result, {"ok": False, "problems": ["未対応の形式"]})

    # 境界: 空文字は対応しない拡張子として扱われる
    def test_run_empty_string_is_unsupported(self):
        result = wire.run({"ext": ""})
        self.assertEqual(result, {"ok": False, "problems": ["未対応の形式"]})

    # 境界: 大文字の拡張子は小文字一致のみ対応するため未対応になる
    def test_run_uppercase_extension_is_unsupported(self):
        result = wire.run({"ext": "TXT"})
        self.assertEqual(result, {"ok": False, "problems": ["未対応の形式"]})

    # 境界: 先頭にドットが付く形式（.txt）は仕様表に無いため未対応になる
    def test_run_leading_dot_is_unsupported(self):
        result = wire.run({"ext": ".txt"})
        self.assertEqual(result, {"ok": False, "problems": ["未対応の形式"]})

    # 省略: params を省略すると空の dict とみなされ、ext が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（ext）が無い時は ValueError にする
    def test_run_missing_ext_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "txt"})

    # 型が違う時（ext が str でない）は ValueError にする
    def test_run_non_str_ext_raises_value_error(self):
        for bad in (1, None, ["txt"], True, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ext": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["txt"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda ext: True):
            out = wire.run({"ext": "txt"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"ext": "pdf"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_text_ext_check_op")


if __name__ == "__main__":
    unittest.main()
