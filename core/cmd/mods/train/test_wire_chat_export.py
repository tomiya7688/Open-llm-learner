import copy
import unittest

import wire_chat_export


# {"責務": "wire_chat_export.run と OP_NAME の振る舞いを検証する", "処理": "正常系・型エラー・欠損キー・非破壊性をそれぞれ試験する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "unittest で実行する"}
class WireChatExportTest(unittest.TestCase):
    # 試験で使う共通の入力を作る
    def _sample_params(self):
        return {
            "messages": [
                {"role": "user", "text": "こんにちは"},
                {"role": "assistant", "text": "はい、こんにちは"},
            ],
            "title": "挨拶の記録",
        }

    # OP_NAME が決められた値であることを確かめる
    def test_op_name_value(self):
        self.assertEqual(wire_chat_export.OP_NAME, "utility_chat_export_op")

    # 正常な入力で辞書が返り、markdown が文字列であることを確かめる
    def test_normal_call_returns_markdown_str(self):
        result = wire_chat_export.run(self._sample_params())
        self.assertIsInstance(result, dict)
        self.assertIn("markdown", result)
        self.assertIsInstance(result["markdown"], str)
        self.assertIn("# 挨拶の記録", result["markdown"])

    # 辞書でない入力で TypeError が出ることを確かめる
    def test_non_dict_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_chat_export.run(["messages", "title"])
        with self.assertRaises(TypeError):
            wire_chat_export.run(None)

    # title が欠けている時に ValueError が出ることを確かめる
    def test_missing_title_raises_value_error(self):
        params = {"messages": []}
        with self.assertRaises(ValueError):
            wire_chat_export.run(params)

    # messages が欠けている時に ValueError が出ることを確かめる
    def test_missing_messages_raises_value_error(self):
        params = {"title": "題名"}
        with self.assertRaises(ValueError):
            wire_chat_export.run(params)

    # 入力の辞書が呼び出し後も変わっていないことを確かめる
    def test_input_dict_not_mutated(self):
        params = self._sample_params()
        before = copy.deepcopy(params)
        wire_chat_export.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
