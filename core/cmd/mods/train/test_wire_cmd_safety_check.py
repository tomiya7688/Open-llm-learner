# wire_cmd_safety_check の試験（unittest）。正常系、範囲外（危険な記号の各種・単独の & は許容・末尾の記号）、必須キー欠落、型違い（int・None・list・bool）、params の型違い（list・None・str）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_cmd_safety_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["危険な記号を含まない時に ok になることを確かめる","セミコロン、&&、パイプ、バッククォートのそれぞれで ok が False になり problems に一件入ることを確かめる","単独の & は危険な記号ではないので ok になることを確かめる","記号が文字列の末尾にあっても検出されることを確かめる","必須キー（cmd）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（str でない値・bool を含む）に ValueError になることを確かめる","params が list・None・str の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_cmd_safety_check as wire


class TestWireCmdSafetyCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 危険な記号を含まないコマンドは ok になり、problems は空になる
    def test_run_returns_ok_for_safe_command(self):
        result = wire.run({"cmd": "python3 train.py --epochs 3"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 空文字列も危険な記号を含まないので ok になる
    def test_run_accepts_empty_string(self):
        result = wire.run({"cmd": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: セミコロンを含むと ok が False になり、「危険な記号」が一件入る
    def test_run_rejects_semicolon(self):
        result = wire.run({"cmd": "ls; rm -rf x"})
        self.assertEqual(result, {"ok": False, "problems": ["危険な記号"]})

    # 範囲外: 連結の && を含むと ok が False になる
    def test_run_rejects_double_ampersand(self):
        result = wire.run({"cmd": "a && b"})
        self.assertEqual(result, {"ok": False, "problems": ["危険な記号"]})

    # 範囲外: パイプを含むと ok が False になる
    def test_run_rejects_pipe(self):
        result = wire.run({"cmd": "cat a.txt | grep x"})
        self.assertEqual(result, {"ok": False, "problems": ["危険な記号"]})

    # 範囲外: バッククォートを含むと ok が False になる
    def test_run_rejects_backtick(self):
        result = wire.run({"cmd": "echo `whoami`"})
        self.assertEqual(result, {"ok": False, "problems": ["危険な記号"]})

    # 境界: 単独の & は危険な記号ではないので ok になる
    def test_run_accepts_single_ampersand(self):
        result = wire.run({"cmd": "echo 'a&b'"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 危険な記号が文字列の末尾にあっても検出される
    def test_run_detects_symbol_at_end(self):
        result = wire.run({"cmd": "ls -la;"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["危険な記号"])

    # 必須キー（cmd）が無い時は ValueError にする
    def test_run_without_cmd_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"command": "ls"})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: str でない値は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (10, 1.5, None, ["ls"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"cmd": bad})

    # bool は型違いとして ValueError にする（str ではないため）
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cmd": True})
        with self.assertRaises(ValueError):
            wire.run({"cmd": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["ls"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # params が str の時も dict ではないので TypeError にする
    def test_run_str_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run("ls")

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda cmd: True):
            result = wire.run({"cmd": "ls"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"cmd": "ls; rm -rf x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_cmd_safety_check_op")


if __name__ == "__main__":
    unittest.main()
