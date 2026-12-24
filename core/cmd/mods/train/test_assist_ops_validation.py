# assist_ops_validation の試験。操作の規格（dict の入力・dict の出力・型の誤りの扱い）と、登録の名前を確かめる
import unittest

import assist_ops_validation


class TestValidationReportOp(unittest.TestCase):
    # {"責務":"検証報告の操作の規格を確かめる","処理":["名前が固定の文字列か確かめる","正しい入力で dict が返ることを確かめる","dict 以外の入力で TypeError になることを確かめる"],"引数":{},"戻り値":{"型":"None"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
    def test_name_is_fixed(self):
        self.assertEqual(assist_ops_validation.OP_NAME, "utility_validation_report_op")
        self.assertIn(assist_ops_validation.OP_NAME, assist_ops_validation.OPS)

    def test_valid_input_returns_dict(self):
        out = assist_ops_validation.run_validation_report(
            {"records": [{"input": "abc", "pred": "x", "gold": "x"}], "reference_inputs": ["abc"]})
        self.assertIsInstance(out, dict)

    def test_missing_keys_raise_value_error(self):
        # 省略された列は空として扱われ、deep_validation の規則（1 件以上必要）で ValueError になる
        with self.assertRaises(ValueError):
            assist_ops_validation.run_validation_report({})

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_validation.run_validation_report([1, 2])


if __name__ == "__main__":
    unittest.main()
