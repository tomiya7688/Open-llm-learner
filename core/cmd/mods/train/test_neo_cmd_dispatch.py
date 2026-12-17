# neo_cmd_dispatch の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"既知のコマンド名の対応・未知の名前・型の誤りを試験する"}}
import unittest

from neo_cmd_dispatch import dispatch_name


class DispatchNameTest(unittest.TestCase):
    # {"責務":{"DispatchNameTest":"dispatch_name の対応結果と拒否する入力を試験する"}}

    # 試験名: 既知のコマンド名は対応する入口の名前になる
    def test_known_commands_map_to_entries(self):
        self.assertEqual(dispatch_name("plan"), "run_plan")
        self.assertEqual(dispatch_name("eval"), "run_eval")
        self.assertEqual(dispatch_name("resume"), "run_resume")
        self.assertEqual(dispatch_name("methods"), "run_methods")
        self.assertEqual(dispatch_name("check"), "run_check")

    # 試験名: 同じ名前を繰り返し渡しても結果は変わらない
    def test_repeated_call_is_stable(self):
        self.assertEqual(dispatch_name("check"), dispatch_name("check"))

    # 試験名: 未知の名前は ValueError になる
    def test_unknown_command_raises_value_error(self):
        with self.assertRaises(ValueError):
            dispatch_name("unknown")

    # 試験名: 大文字や前後の空白は補正せず、未知として ValueError になる
    def test_case_and_space_are_not_normalized(self):
        with self.assertRaises(ValueError):
            dispatch_name("Plan")
        with self.assertRaises(ValueError):
            dispatch_name(" plan")

    # 試験名: 空文字は未知のコマンドとして ValueError になる
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            dispatch_name("")

    # 試験名: str 以外の型は TypeError になる
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            dispatch_name(None)
        with self.assertRaises(TypeError):
            dispatch_name(1)


if __name__ == "__main__":
    unittest.main()
