# wire_file_stem_check の試験（unittest）。正常系（拡張子あり・複数の「.」・拡張子なし・先頭だけの「.」）、範囲外（空・区切り文字）、必須キー欠落、型違い（name が str でない・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_file_stem_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["拡張子ありの名前から拡張子を除いた基本部分が返ることを確かめる","最後の「.」だけを区切りにすることを確かめる","拡張子が無い名前と先頭だけの「.」の名前はそのまま返ることを確かめる","空の名前と区切り文字を含む名前が neo 側の ValueError になることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（name が str でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_file_stem_check as wire


class TestWireFileStemCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 拡張子のある名前から拡張子を除いた基本部分を result に入れて返す
    def test_run_strips_extension(self):
        result = wire.run({"name": "report.txt"})
        self.assertEqual(result, {"result": "report"})

    # 境界: 「.」が複数あるときは最後の「.」より前を基本部分とする
    def test_run_uses_last_dot(self):
        result = wire.run({"name": "archive.tar.gz"})
        self.assertEqual(result, {"result": "archive.tar"})

    # 境界: 拡張子が無い名前はそのまま返る
    def test_run_without_extension_returns_name(self):
        result = wire.run({"name": "Makefile"})
        self.assertEqual(result, {"result": "Makefile"})

    # 境界: 先頭だけに「.」がある名前（.bashrc など）は拡張子なしとしてそのまま返る
    def test_run_leading_dot_only_returns_name(self):
        result = wire.run({"name": ".bashrc"})
        self.assertEqual(result, {"result": ".bashrc"})

    # 境界: 末尾が「.」だけの名前は、その前の部分を返す
    def test_run_trailing_dot_returns_prefix(self):
        result = wire.run({"name": "abc."})
        self.assertEqual(result, {"result": "abc"})

    # 範囲外: 空の名前は ValueError にする
    def test_run_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": ""})

    # 範囲外: 区切り文字（「/」「\」）を含む名前は ValueError にする
    def test_run_separator_raises_value_error(self):
        for bad in ("a/b.txt", "a\\b.txt", "dir/"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "a.txt"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["a.txt"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（name が bool）は str の型違いとして ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a.txt"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: 42):
            out = wire.run({"name": "a.txt"})
        self.assertEqual(out, {"result": 42})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "photo.final.png"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_file_stem_check_op")


if __name__ == "__main__":
    unittest.main()
