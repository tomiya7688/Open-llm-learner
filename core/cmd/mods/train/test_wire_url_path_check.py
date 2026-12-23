# wire_url_path_check の試験（unittest）。正常系（問題なし）、問題の集め方（複数・順序）、空文字・空白・制御文字・.. の検出、必須キー欠落、型違い（path が str でない・bool）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_url_path_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無いパスで ok が True と空の problems になることを確かめる","先頭の / が無い、.. を含む、空白や制御文字を含む時に、それぞれ問題が集められることを確かめる","問題が複数ある時に全部集まり、順序が保たれることを確かめる","必須キー（path）が無い時に ValueError になることを確かめる","path が str でない時（int・None・bytes・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時と空の dict の時に ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_url_path_check as wire


class TestWireUrlPathCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題の検出・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 問題の無いパスは ok が True で problems が空になる
    def test_run_ok_for_valid_path(self):
        result = wire.run({"path": "/docs/guide"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: ルート「/」は有効なパスとして ok になる
    def test_run_root_path_is_ok(self):
        result = wire.run({"path": "/"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 先頭が / でないパスは問題として一件返る
    def test_run_reports_missing_leading_slash(self):
        result = wire.run({"path": "docs"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 「..」を含むパスは問題として返る
    def test_run_reports_parent_reference(self):
        result = wire.run({"path": "/a/../b"})
        self.assertFalse(result["ok"])
        self.assertIn(".. を含めることはできません", result["problems"])

    # 範囲外: 空白や制御文字を含むパスは問題として返る
    def test_run_reports_space_and_control_chars(self):
        for bad in ("/a b", "/a\tb", "/a\nb"):
            with self.subTest(bad=bad):
                result = wire.run({"path": bad})
                self.assertFalse(result["ok"])
                self.assertIn("空白または制御文字を含めることはできません", result["problems"])

    # 境界: 空文字は先頭が / でないため問題になる
    def test_run_empty_string_is_not_ok(self):
        result = wire.run({"path": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["先頭は / である必要があります"])

    # 範囲外: 複数の問題は全部集められ、問題の順序は保たれる
    def test_run_collects_all_problems_in_order(self):
        result = wire.run({"path": "a b.."})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            [
                "先頭は / である必要があります",
                ".. を含めることはできません",
                "空白または制御文字を含めることはできません",
            ],
        )

    # 省略: params を省略すると空の dict とみなされ、path が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（path）が無い時は ValueError にする
    def test_run_missing_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "/a"})

    # 型違い: path が str でない時は ValueError にする（bool も含む）
    def test_run_non_str_path_raises_value_error(self):
        for bad in (1, None, b"/a", ["/a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"path": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["/a"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda path: [path]):
            out = wire.run({"path": "/a"})
        self.assertEqual(out, {"result": ["/a"]})

    # 範囲外: 余分なキーは読まれず、そのまま無視される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"path": "/a", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"path": "a b.."}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_url_path_check_op")


if __name__ == "__main__":
    unittest.main()
