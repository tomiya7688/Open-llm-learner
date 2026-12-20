# wire_batch_size_fit_check の run の入出力と型エラーを確かめる unittest。
# {"責務":{"module":"run が batch_size_fit_check の結果を dict で返すこと、必須項目と型の検査が ValueError / TypeError になることを確かめる"},
#  "処理":["正しい params で dict が返ることを確かめる","batch_width が無い時の ValueError を確かめる","free_gb が文字列の時の ValueError を確かめる","params が list の時の TypeError を確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待と違う結果の時"}}
import unittest

from wire_batch_size_fit_check import run


class WireBatchSizeFitCheckTest(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["正常な入力で dict が返ることを確かめる","必須項目と型の誤りを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_returns_dict_for_valid_params(self):
        # 正しい入力では batch_size_fit_check の結果の dict が返る
        result = run({"batch_width": 8, "free_gb": 12.0})
        self.assertIsInstance(result, dict)

    def test_missing_batch_width_raises_value_error(self):
        # batch_width が無い時は ValueError
        with self.assertRaises(ValueError):
            run({"free_gb": 12.0})

    def test_string_free_gb_raises_value_error(self):
        # free_gb が文字列の時は ValueError
        with self.assertRaises(ValueError):
            run({"batch_width": 8, "free_gb": "12.0"})

    def test_list_params_raises_type_error(self):
        # params が list の時は TypeError
        with self.assertRaises(TypeError):
            run([1, 2])


if __name__ == "__main__":
    unittest.main()
