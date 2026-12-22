# wire_file_ext_check の試験（unittest）。正常系（対応する拡張子・大文字小文字・パス）、範囲外（非対応・拡張子なし・空）、必須キー欠落、型違い（非 str・bool）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_file_ext_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応する拡張子（.safetensors・.json・.gguf）で ok が True になることを確かめる","大文字の拡張子も小文字に直して ok が True になることを確かめる","パス付きの名前でも末尾の名前の拡張子で判定されることを確かめる","非対応の拡張子で ok が False と問題の説明 1 件になることを確かめる","拡張子が無い名前と空の名前で問題の説明が返ることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（非 str・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_file_ext_check as wire


class TestWireFileExtCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応する拡張子（.safetensors）なら ok が True で ext と problems の空一覧を返す
    def test_run_accepts_safetensors(self):
        result = wire.run({"name": "model.safetensors"})
        self.assertEqual(result, {"ok": True, "ext": ".safetensors", "problems": []})

    # 正常系: 対応する拡張子（.json・.gguf）も ok が True になる
    def test_run_accepts_json_and_gguf(self):
        for name, ext in (("config.json", ".json"), ("weights.gguf", ".gguf")):
            with self.subTest(name=name):
                result = wire.run({"name": name})
                self.assertEqual(result, {"ok": True, "ext": ext, "problems": []})

    # 正常系: 大文字の拡張子は小文字にして比較し、ok が True になる
    def test_run_is_case_insensitive(self):
        result = wire.run({"name": "MODEL.GGUF"})
        self.assertEqual(result, {"ok": True, "ext": ".gguf", "problems": []})

    # 正常系: パス付きの名前は末尾の名前から拡張子を取る（区切りは / も \ も扱う）
    def test_run_uses_last_path_component(self):
        for name in ("out/dir/model.json", "C:\\data\\model.safetensors"):
            with self.subTest(name=name):
                self.assertTrue(wire.run({"name": name})["ok"])

    # 範囲外: 非対応の拡張子は ok が False で、理由を 1 件返す
    def test_run_unsupported_extension_reports_one_problem(self):
        result = wire.run({"name": "photo.png"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["ext"], ".png")
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 拡張子が無い名前は ok が False で、拡張子が無い理由を返す
    def test_run_name_without_extension(self):
        result = wire.run({"name": "README"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["ext"], "")
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 先頭のドットだけの名前（.json）は拡張子なしとして扱う
    def test_run_dotfile_name_has_no_extension(self):
        result = wire.run({"name": ".json"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["ext"], "")

    # 範囲外: 空や空白だけの名前は ok が False で、空の理由を返す
    def test_run_blank_name_reports_empty(self):
        for name in ("", "   "):
            with self.subTest(name=name):
                result = wire.run({"name": name})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["ファイル名が空です"])

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "model.json"})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["model.json"], b"model.json"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str ではないので ValueError にする（bool を拒否する）
    def test_run_bool_name_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["model.json"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "model.json"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "photo.png"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_file_ext_check_op")


if __name__ == "__main__":
    unittest.main()
