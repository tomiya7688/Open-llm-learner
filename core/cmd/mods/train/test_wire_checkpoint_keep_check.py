# wire_checkpoint_keep_check の run の振る舞いを確かめる単体試験。
# {"責務":"正常系（keep_count が int）と、keep 欠落・saved の型違い・params の型違いの異常系を確かめる","処理":["keep=3, saved=5 で keep_count が int かを確認する","keep が無い時 ValueError を確認する","saved が文字列の時 ValueError を確認する","params が list の時 TypeError を確認する"],"引数":{"なし":"unittest から実行される"},"戻り値":{"型":"なし","内容":"unittest の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験の失敗は unittest が報告する"}
import unittest

from wire_checkpoint_keep_check import OP_NAME, run


# 操作の run を試験するクラス
# {"責務":"run の正常系と異常系を確かめる","処理":"各試験メソッドが run を呼び、戻り値または例外を確認する","引数":{"なし":"unittest が生成する"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
class WireCheckpointKeepCheckTest(unittest.TestCase):
    # 操作の名前が規格どおりであることを確認する
    # {"責務":"OP_NAME の値を確認する","処理":"固定の文字列と比べる","引数":{"なし":"なし"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_checkpoint_keep_check_op")

    # keep=3, saved=5 で keep_count が int で返ることを確認する
    # {"責務":"正常系の戻り値の型と値を確認する","処理":"run({'keep': 3, 'saved': 5}) を呼び、keep_count が int で 2 であることを確かめる","引数":{"なし":"なし"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
    def test_keep_count_is_int(self):
        result = run({"keep": 3, "saved": 5})
        self.assertIn("keep_count", result)
        self.assertIsInstance(result["keep_count"], int)
        self.assertEqual(result["keep_count"], 2)

    # 呼び出し元の dict が変更されないことを確認する
    # {"責務":"params を変更しないことを確かめる","処理":"試験用の dict を渡し、呼び出し後も同じ内容かを比べる","引数":{"なし":"なし"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
    def test_params_not_mutated(self):
        params = {"keep": 3, "saved": 5}
        run(params)
        self.assertEqual(params, {"keep": 3, "saved": 5})

    # keep が無い時 ValueError になることを確認する
    # {"責務":"keep 欠落の異常系を確かめる","処理":"keep を含まない dict で run を呼び、ValueError を確認する","引数":{"なし":"なし"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
    def test_missing_keep_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"saved": 5})

    # saved が文字列の時 ValueError になることを確認する
    # {"責務":"saved の型違いの異常系を確かめる","処理":"saved を文字列にして run を呼び、ValueError を確認する","引数":{"なし":"なし"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
    def test_string_saved_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"keep": 3, "saved": "5"})

    # params が list の時 TypeError になることを確認する
    # {"責務":"params の型違いの異常系を確かめる","処理":"list を渡して run を呼び、TypeError を確認する","引数":{"なし":"なし"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([3, 5])


if __name__ == "__main__":
    unittest.main()
