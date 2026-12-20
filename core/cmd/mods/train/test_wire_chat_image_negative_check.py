# wire_chat_image_negative_check の run が、点検結果の dict を返し、入力の検査を行うことを確かめる単体試験。
# {"責務":{"module":"wire_chat_image_negative_check.run の戻り値の型と、ValueError・TypeError の発生を確かめる"},
#  "処理":["negative=\"ぼやけ\" で戻り値が dict であることを確かめる","negative が無い時 ValueError を確かめる","negative が数値の時 ValueError を確かめる","params が list の時 TypeError を確かめる"],
#  "引数":{"なし":"unittest が起動する"},
#  "戻り値":{"型":"なし","内容":"unittest の結果を標準出力に出す"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待と異なる結果の時"}}
import unittest

from wire_chat_image_negative_check import OP_NAME, run


# {"責務":"wire_chat_image_negative_check.run の振る舞いを試験する","処理":["正常系で dict が返ることを確かめる","異常系で ValueError・TypeError が出ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class WireChatImageNegativeCheckTest(unittest.TestCase):
    # 操作の名前が規格どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_chat_image_negative_check_op")

    # 正常な negative で dict が返ることを確かめる
    def test_returns_dict(self):
        result = run({"negative": "ぼやけ"})
        self.assertIsInstance(result, dict)

    # negative が無い時 ValueError になることを確かめる
    def test_missing_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # negative が数値の時 ValueError になることを確かめる
    def test_numeric_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"negative": 1})

    # params が list の時 TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])

    # 呼び出し元の params が変更されないことを確かめる
    def test_params_not_mutated(self):
        params = {"negative": "ぼやけ"}
        run(params)
        self.assertEqual(params, {"negative": "ぼやけ"})


if __name__ == "__main__":
    unittest.main()
