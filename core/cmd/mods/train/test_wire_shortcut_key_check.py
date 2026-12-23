# wire_shortcut_key_check の試験（unittest）。正常系（正しい割り当て・大文字小文字）、範囲外（修飾キーだけ・空・記号・連続した「+」）、必須キー欠落、型違い（shortcut が str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_shortcut_key_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい割り当てで ok が True になることを確かめる","大文字を含んでも小文字として正しく扱われることを確かめる","修飾キーだけ・空・記号を含む割り当てで ok が False と問題の説明になることを確かめる","必須キー（shortcut）が無い時に ValueError になることを確かめる","型が違う時（shortcut が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_shortcut_key_check as wire


class TestWireShortcutKeyCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 修飾キーと英字の正しい割り当てなら ok が True で problems は空
    def test_run_accepts_valid_shortcut(self):
        result = wire.run({"shortcut": "ctrl+shift+s"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 大文字や前後の空白を含んでも小文字として正しく扱う
    def test_run_accepts_uppercase_and_spaces(self):
        result = wire.run({"shortcut": "  Ctrl+Shift+S  "})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 修飾キーなしの単独キー（数字を含む）も正しい
    def test_run_accepts_single_key_without_modifier(self):
        result = wire.run({"shortcut": "f5"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 修飾キーだけでは押すキーが決まらないので ok が False になる
    def test_run_modifier_only_is_invalid(self):
        result = wire.run({"shortcut": "ctrl+shift"})
        self.assertEqual(result, {"ok": False, "problems": ["割り当てが不正"]})

    # 境界: 空の文字列と空白だけの文字列は ok が False になる
    def test_run_empty_or_blank_is_invalid(self):
        for bad in ("", "   "):
            with self.subTest(bad=bad):
                result = wire.run({"shortcut": bad})
                self.assertEqual(result, {"ok": False, "problems": ["割り当てが不正"]})

    # 範囲外: 記号や空の部品（連続した「+」）を含むと ok が False になる
    def test_run_invalid_parts_are_invalid(self):
        for bad in ("ctrl++s", "ctrl+s!", "ctrl+", "+s", "ctrl+sh ift+s"):
            with self.subTest(bad=bad):
                result = wire.run({"shortcut": bad})
                self.assertEqual(result, {"ok": False, "problems": ["割り当てが不正"]})

    # 必須キー（shortcut）が無い時は ValueError にする
    def test_run_missing_shortcut_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "ctrl+s"})

    # 省略: params を省略すると空の dict とみなされ、shortcut が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（shortcut が str でない）は ValueError にする
    def test_run_non_str_shortcut_raises_value_error(self):
        for bad in (1, 1.5, None, ["ctrl", "s"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"shortcut": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["ctrl+s"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda shortcut: True):
            out = wire.run({"shortcut": "ctrl+s"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"shortcut": "ctrl+shift+s"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_shortcut_key_check_op")


if __name__ == "__main__":
    unittest.main()
