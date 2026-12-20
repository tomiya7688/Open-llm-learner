# wire_chat_image_resolution_check の run が、検査結果の dict を返すことと、入力違反で例外になることを確かめる単体試験。
# {"責務":"run の正常系（dict を返す）と異常系（ValueError・TypeError）を確かめる","処理":["width=512, height=512 で dict が返ることを確かめる","width が無い時 ValueError になることを確かめる","height が文字列の時 ValueError になることを確かめる","params が list の時 TypeError になることを確かめる"],"引数":{"なし":"unittest が実行する"},"戻り値":{"型":"なし","内容":"unittest の結果で合否を示す"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と異なる結果の時"}}
import unittest

import wire_chat_image_resolution_check as wire


# wire_chat_image_resolution_check の run を試験するクラス
class TestWireChatImageResolutionCheck(unittest.TestCase):
    # {"責務":"正常な幅と高さで dict が返ることを確かめる","処理":["width=512, height=512 を渡す","戻り値が dict であることを確かめる"],"引数":{"self":"unittest のインスタンス"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"戻り値が dict でない時"}}
    def test_returns_dict_for_valid_size(self):
        # 正常な入力では検査結果の dict が返る
        result = wire.run({"width": 512, "height": 512})
        self.assertIsInstance(result, dict)

    # {"責務":"width が無い時に ValueError になることを確かめる","処理":["height だけを持つ params を渡す","ValueError が出ることを確かめる"],"引数":{"self":"unittest のインスタンス"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_missing_width_raises_value_error(self):
        # 必須の width が無いと ValueError にする
        with self.assertRaises(ValueError):
            wire.run({"height": 512})

    # {"責務":"height が文字列の時に ValueError になることを確かめる","処理":["height を文字列にした params を渡す","ValueError が出ることを確かめる"],"引数":{"self":"unittest のインスタンス"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_string_height_raises_value_error(self):
        # int でない height は ValueError にする
        with self.assertRaises(ValueError):
            wire.run({"width": 512, "height": "512"})

    # {"責務":"params が list の時に TypeError になることを確かめる","処理":["list を params として渡す","TypeError が出ることを確かめる"],"引数":{"self":"unittest のインスタンス"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"TypeError が出ない時"}}
    def test_list_params_raises_type_error(self):
        # dict 以外の params は TypeError にする
        with self.assertRaises(TypeError):
            wire.run([512, 512])


if __name__ == "__main__":
    unittest.main()
