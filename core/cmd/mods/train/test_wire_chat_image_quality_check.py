# wire_chat_image_quality_check の試験（unittest）。正常系、型・必須項目の誤り、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_image_quality_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["quality=standard で戻り値が dict になることを確かめる","quality が無い時、数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_image_quality_check as wire


class TestWireChatImageQualityCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: quality="standard" を渡すと戻り値は dict になる
    def test_run_returns_dict_for_standard_quality(self):
        result = wire.run({"quality": "standard"})
        self.assertIsInstance(result, dict)

    # quality が無い時は ValueError にする
    def test_run_without_quality_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # quality が数値の時は ValueError にする
    def test_run_with_numeric_quality_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"quality": 1})

    # params が list の時は TypeError にする
    def test_run_with_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["quality"])

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_image_quality_check_op")


if __name__ == "__main__":
    unittest.main()
