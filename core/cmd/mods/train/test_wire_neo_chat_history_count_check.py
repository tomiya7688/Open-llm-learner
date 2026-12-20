# wire_neo_chat_history_count_check の run の振る舞いを確かめる単体試験。
# {"責務":{"module":"run の戻り値の型、count の必須・型チェック、params の型チェックを検証する"},
#  "処理":["count=0 と count=10 で戻り値が dict になることを確かめる","count が無い時、文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の試験結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from wire_neo_chat_history_count_check import run


# {"責務":"wire_neo_chat_history_count_check.run の試験をまとめる","処理":["正常系の戻り値の型を確かめる","異常系の例外を確かめる"],"引数":{"なし":"unittest.TestCase の規約に従う"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は assert で報告する"}}
class TestWireNeoChatHistoryCountCheck(unittest.TestCase):
    # 正常系: count=0 と count=10 で戻り値が dict になること
    def test_run_returns_dict_for_count_zero_and_ten(self):
        self.assertIsInstance(run({"count": 0}), dict)
        self.assertIsInstance(run({"count": 10}), dict)

    # 異常系: count が無い時は ValueError
    def test_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # 異常系: count が文字列の時は ValueError
    def test_string_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"count": "10"})

    # 異常系: params が list の時は TypeError
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([{"count": 1}])


if __name__ == "__main__":
    unittest.main()
