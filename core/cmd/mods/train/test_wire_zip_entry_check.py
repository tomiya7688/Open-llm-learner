# wire_zip_entry_check の試験（unittest）。正常系（問題なし・「..」・「/」・両方）、境界（空文字・区切りの似た名前）、必須キー欠落、型違い（str 以外・bool）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_zip_entry_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["安全な名前で ok が True になることを確かめる","「..」を含む名前で problems に説明が入ることを確かめる","「/」で始まる名前で problems に説明が入ることを確かめる","両方を含む名前で問題が二件になることを確かめる","「..」を含むだけの名前（途中の..）と、「/」を途中に含むだけの名前は問題なしになることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（str 以外、bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると name 欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_zip_entry_check as wire


class TestWireZipEntryCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 問題の無い名前なら ok が True で problems が空になる
    def test_run_safe_name_is_ok(self):
        result = wire.run({"name": "dir/file.txt"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 「..」を含む名前は問題として返す
    def test_run_dotdot_is_problem(self):
        result = wire.run({"name": "../secret.txt"})
        self.assertEqual(result, {"ok": False, "problems": ["「..」を含む"]})

    # 範囲外: 「/」で始まる名前は問題として返す
    def test_run_leading_slash_is_problem(self):
        result = wire.run({"name": "/etc/passwd"})
        self.assertEqual(result, {"ok": False, "problems": ["「/」で始まる"]})

    # 範囲外: 「..」と先頭の「/」の両方を含む時は問題が二件になる（順序は neo 側の順）
    def test_run_both_problems_listed_in_order(self):
        result = wire.run({"name": "/a/../b"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["「..」を含む", "「/」で始まる"]},
        )

    # 境界: 途中に「/」があるだけの名前は問題なし（先頭でなければ問題にしない）
    def test_run_inner_slash_is_ok(self):
        result = wire.run({"name": "a/b/c"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 「.」が一つだけの名前は「..」ではないので問題なし
    def test_run_single_dot_is_ok(self):
        result = wire.run({"name": "a.b"})
        self.assertTrue(result["ok"])

    # 境界: 空文字の名前は str なので検査が行われ、問題なしとして返る
    def test_run_empty_string_is_ok(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], {"k": "v"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a.txt"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "a.txt"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "../x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_zip_entry_check_op")


if __name__ == "__main__":
    unittest.main()
