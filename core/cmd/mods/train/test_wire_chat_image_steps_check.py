# wire_chat_image_steps_check の run を検査する単体試験。
# {"責務":"run の正常系（戻り値が dict）と異常系（ValueError・TypeError）を確かめる","処理":["steps=20 で dict が返ることを確かめる","steps の欠落、文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest の試験を実行する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest の失敗として報告する"}}
import unittest

from wire_chat_image_steps_check import run


# {"責務":"wire_chat_image_steps_check.run の試験をまとめる","処理":"正常系と異常系の試験メソッドを持つ","引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"各試験メソッドが失敗を報告する"}}
class TestWireChatImageStepsCheck(unittest.TestCase):
    # 正常な手数で戻り値が dict になることを確かめる
    def test_steps_20_returns_dict(self):
        result = run({"steps": 20})
        self.assertIsInstance(result, dict)

    # steps が無い時に ValueError になることを確かめる
    def test_missing_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # steps が文字列の時に ValueError になることを確かめる
    def test_string_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"steps": "20"})

    # params が list の時に TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
