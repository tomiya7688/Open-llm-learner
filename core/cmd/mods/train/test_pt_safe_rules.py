# pt_safe_rules の試験（Issue #67）。ファイルは使わず、命令の列と名前の列だけで確かめる。
import unittest

import pt_safe_rules


# {"責務":{"PtSafeRulesTest":"check_ops と check_zip_names の判定を試験する"},
#  "処理":["安全な命令の列が通ることを確かめる","危険なグローバルや実行系の命令が指摘されることを確かめる","型の誤りが ValueError になることを確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest が結果を報告する）",
#  "副作用":"なし",
#  "エラー":"試験が失敗した時は unittest が報告する"}
class PtSafeRulesTest(unittest.TestCase):

    # {"責務":{"test_plain_state_dict_is_safe":"通常の state_dict 相当の命令は安全と判定されることを確かめる"},
    #  "処理":["安全な命令の列を渡す","safe が true で findings が空か確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_plain_state_dict_is_safe(self):
        ops = [
            {"op": "PROTO", "arg": "2"},
            {"op": "GLOBAL", "arg": "collections OrderedDict"},
            {"op": "BINPUT", "arg": None},
            {"op": "STOP", "arg": None},
        ]
        # GLOBAL は collections.OrderedDict で危険ではない
        result = pt_safe_rules.check_ops(ops)
        self.assertTrue(result["safe"])
        self.assertEqual(result["findings"], [])

    # {"責務":{"test_empty_ops_is_safe":"空の命令の列は安全と判定されることを確かめる"},
    #  "処理":["空の list を渡す","safe が true か確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_empty_ops_is_safe(self):
        result = pt_safe_rules.check_ops([])
        self.assertTrue(result["safe"])

    # {"責務":{"test_dangerous_global_is_found":"GLOBAL の危険な名前が指摘されることを確かめる"},
    #  "処理":["os system の GLOBAL を含む列を渡す","index と reason を確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_dangerous_global_is_found(self):
        ops = [{"op": "PROTO", "arg": "2"}, {"op": "GLOBAL", "arg": "os system"}]
        result = pt_safe_rules.check_ops(ops)
        self.assertFalse(result["safe"])
        self.assertEqual(result["findings"][0]["index"], 1)
        self.assertIn("os.system", result["findings"][0]["reason"])

    # {"責務":{"test_stack_global_is_found":"STACK_GLOBAL は引数が無くても危険な名前を指摘できることを確かめる"},
    #  "処理":["引数の無い STACK_GLOBAL を渡す","引数が無いので指摘されないことを確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_stack_global_without_arg_is_not_flagged(self):
        ops = [{"op": "STACK_GLOBAL", "arg": None}]
        result = pt_safe_rules.check_ops(ops)
        self.assertTrue(result["safe"])

    # {"責務":{"test_stack_global_dotted_name_is_found":"STACK_GLOBAL でも module.name の形の危険な名前が指摘されることを確かめる"},
    #  "処理":["subprocess.Popen を arg に持つ STACK_GLOBAL を渡す","指摘されることを確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_stack_global_dotted_name_is_found(self):
        ops = [{"op": "STACK_GLOBAL", "arg": "subprocess.Popen"}]
        result = pt_safe_rules.check_ops(ops)
        self.assertFalse(result["safe"])
        self.assertEqual(result["findings"][0]["index"], 0)

    # {"責務":{"test_reduce_is_code_executing":"REDUCE は code-executing opcode として指摘されることを確かめる"},
    #  "処理":["REDUCE を含む列を渡す","reason に code-executing opcode が入るか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_reduce_is_code_executing(self):
        result = pt_safe_rules.check_ops([{"op": "REDUCE", "arg": None}])
        self.assertFalse(result["safe"])
        self.assertIn("code-executing opcode", result["findings"][0]["reason"])

    # {"責務":{"test_inst_and_obj_are_code_executing":"INST と OBJ も指摘されることを確かめる"},
    #  "処理":["INST と OBJ を別々に渡す","それぞれ指摘されるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_inst_and_obj_are_code_executing(self):
        for name in ("INST", "OBJ"):
            with self.subTest(op=name):
                result = pt_safe_rules.check_ops([{"op": name, "arg": "x"}])
                self.assertFalse(result["safe"])

    # {"責務":{"test_newobj_ex_is_reported":"NEWOBJ_EX も指摘されることを確かめる"},
    #  "処理":["NEWOBJ_EX を渡す","指摘されるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_newobj_ex_is_reported(self):
        result = pt_safe_rules.check_ops([{"op": "NEWOBJ_EX", "arg": None}])
        self.assertFalse(result["safe"])

    # {"責務":{"test_unknown_op_is_allowed":"未知の命令名は指摘されないことを確かめる"},
    #  "処理":["未知の命令名を渡す","安全と判定されるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_unknown_op_is_allowed(self):
        result = pt_safe_rules.check_ops([{"op": "FUTURE_OP", "arg": "abc"}])
        self.assertTrue(result["safe"])

    # {"責務":{"test_findings_keep_order":"複数の指摘が位置の順に並ぶことを確かめる"},
    #  "処理":["危険な命令を二つ含む列を渡す","index が昇順か確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_findings_keep_order(self):
        ops = [
            {"op": "GLOBAL", "arg": "builtins eval"},
            {"op": "REDUCE", "arg": None},
            {"op": "GLOBAL", "arg": "builtins exec"},
        ]
        result = pt_safe_rules.check_ops(ops)
        indexes = [f["index"] for f in result["findings"]]
        self.assertEqual(indexes, [0, 1, 2])

    # {"責務":{"test_check_ops_rejects_non_list":"ops が list でない時に ValueError になることを確かめる"},
    #  "処理":["tuple と None を渡す","ValueError になるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_check_ops_rejects_non_list(self):
        for bad in (("a",), None, "GLOBAL"):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    pt_safe_rules.check_ops(bad)

    # {"責務":{"test_check_ops_rejects_bad_item":"命令の要素の型が違う時に ValueError になることを確かめる"},
    #  "処理":["dict でない要素、op が文字列でない要素、arg が不正な要素を渡す","ValueError になるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_check_ops_rejects_bad_item(self):
        bad_lists = [
            ["GLOBAL"],
            [{"op": 1, "arg": None}],
            [{"op": "GLOBAL", "arg": 3}],
        ]
        for bad in bad_lists:
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    pt_safe_rules.check_ops(bad)

    # {"責務":{"test_valid_zip_names_are_ok":"正しい torch zip の名前の並びが ok になることを確かめる"},
    #  "処理":["最上位フォルダ archive の下に data.pkl と version を置いた名前を渡す","ok が true で problems が空か確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_valid_zip_names_are_ok(self):
        names = ["archive/data.pkl", "archive/version", "archive/data/0", "archive/byteorder"]
        result = pt_safe_rules.check_zip_names(names)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # {"責務":{"test_zip_missing_version":"version が無い zip を問題として指摘することを確かめる"},
    #  "処理":["version を抜いた名前を渡す","problems に version の不足が入るか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_zip_missing_version(self):
        result = pt_safe_rules.check_zip_names(["archive/data.pkl", "archive/data/0"])
        self.assertFalse(result["ok"])
        self.assertTrue(any("version" in p for p in result["problems"]))

    # {"責務":{"test_zip_missing_data_pkl":"data.pkl が無い zip を問題として指摘することを確かめる"},
    #  "処理":["data.pkl を抜いた名前を渡す","problems に data.pkl の不足が入るか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_zip_missing_data_pkl(self):
        result = pt_safe_rules.check_zip_names(["archive/version"])
        self.assertFalse(result["ok"])
        self.assertTrue(any("data.pkl" in p for p in result["problems"]))

    # {"責務":{"test_zip_two_top_folders":"最上位フォルダが二つあると問題になることを確かめる"},
    #  "処理":["二つのフォルダにまたがる名前を渡す","ok が false か確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_zip_two_top_folders(self):
        names = ["a/data.pkl", "a/version", "b/data/0"]
        result = pt_safe_rules.check_zip_names(names)
        self.assertFalse(result["ok"])

    # {"責務":{"test_zip_parent_traversal_is_problem":"..を含む名前が危険として指摘されることを確かめる"},
    #  "処理":["../ を含む名前を混ぜて渡す","危険な名前として problems に入るか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_zip_parent_traversal_is_problem(self):
        names = ["archive/data.pkl", "archive/version", "archive/../../evil"]
        result = pt_safe_rules.check_zip_names(names)
        self.assertFalse(result["ok"])
        self.assertTrue(any("危険な名前" in p for p in result["problems"]))

    # {"責務":{"test_zip_absolute_path_is_problem":"絶対パスの名前が危険として指摘されることを確かめる"},
    #  "処理":["/etc/passwd と C:\\ で始まる名前を渡す","両方が危険な名前として入るか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_zip_absolute_path_is_problem(self):
        for bad in ("/etc/passwd", "C:\\x\\y"):
            with self.subTest(name=bad):
                result = pt_safe_rules.check_zip_names(["archive/data.pkl", "archive/version", bad])
                self.assertFalse(result["ok"])
                self.assertTrue(any("危険な名前" in p for p in result["problems"]))

    # {"責務":{"test_empty_zip_is_problem":"空の名前の列が問題になることを確かめる"},
    #  "処理":["空の list を渡す","ok が false か確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_empty_zip_is_problem(self):
        result = pt_safe_rules.check_zip_names([])
        self.assertFalse(result["ok"])

    # {"責務":{"test_check_zip_names_rejects_non_list":"names が list でない時に ValueError になることを確かめる"},
    #  "処理":["文字列と None を渡す","ValueError になるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_check_zip_names_rejects_non_list(self):
        for bad in ("archive/data.pkl", None):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    pt_safe_rules.check_zip_names(bad)

    # {"責務":{"test_check_zip_names_rejects_non_str_item":"名前の要素が文字列でない時に ValueError になることを確かめる"},
    #  "処理":["数値を含む list を渡す","ValueError になるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_check_zip_names_rejects_non_str_item(self):
        with self.assertRaises(ValueError):
            pt_safe_rules.check_zip_names(["archive/data.pkl", 3])

    # {"責務":{"test_dangerous_globals_set_contains_expected":"固定の危険な名前の集合に代表的な名前が入っていることを確かめる"},
    #  "処理":["DANGEROUS_GLOBALS の中身を確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_dangerous_globals_set_contains_expected(self):
        for name in ("os.system", "subprocess.Popen", "builtins.eval", "builtins.exec",
                     "builtins.__import__", "posix.system", "nt.system", "pty.spawn"):
            with self.subTest(name=name):
                self.assertIn(name, pt_safe_rules.DANGEROUS_GLOBALS)


if __name__ == "__main__":
    unittest.main()
