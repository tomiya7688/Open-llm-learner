# wire_chat_image_prompt_check の run の振る舞いを確かめる単体試験。
# {"責務":{"module":"run の戻り値の型、prompt の必須・型チェック、params の型チェックを検証する"},
#  "処理":["prompt=\"青い空の絵\" で戻り値が dict になることを確かめる","prompt が無い時、数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の試験結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from wire_chat_image_prompt_check import run


# {"責務":"wire_chat_image_prompt_check.run の試験をまとめる","処理":["正常系の戻り値の型を確かめる","異常系の例外を確かめる"],"引数":{"なし":"unittest.TestCase の規約に従う"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は assert で報告する"}}
class TestWireChatImagePromptCheck(unittest.TestCase):
    # 正常系: prompt="青い空の絵" で戻り値が dict になること
    def test_run_returns_dict_for_prompt(self):
        self.assertIsInstance(run({"prompt": "青い空の絵"}), dict)

    # 異常系: prompt が無い時は ValueError
    def test_missing_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # 異常系: prompt が数値の時は ValueError
    def test_numeric_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"prompt": 10})

    # 異常系: params が list の時は TypeError
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([{"prompt": "青い空の絵"}])


if __name__ == "__main__":
    unittest.main()
