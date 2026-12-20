# チェックポイント保存間隔の検査を包む操作（wire_checkpoint_interval_check）の試験。
# {"責務":"run の正常系（dict の戻り値）と、必須キー・型・params の型の異常系を確認する","処理":["正常系は interval=100, total_steps=1000 で dict が返ることを確認する","異常系は ValueError と TypeError が上がることを確認する"],"引数":"なし（unittest から実行する）","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"検査が失敗した時は unittest の失敗として報告する"}
import unittest

from wire_checkpoint_interval_check import OP_NAME, run


# {"責務":"run の入出力と例外の規則を確かめる試験クラス","処理":["戻り値の型を確認する","不正な params で例外が上がることを確認する"],"引数":"なし","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
class TestWireCheckpointIntervalCheck(unittest.TestCase):
    # 操作の名前が規定どおりであることを確認する
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_checkpoint_interval_check_op")

    # 正常な入力で dict が返ることを確認する
    def test_returns_dict(self):
        result = run({"interval": 100, "total_steps": 1000})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])

    # interval が無い時は ValueError になることを確認する
    def test_missing_interval_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"total_steps": 1000})

    # total_steps が文字列の時は ValueError になることを確認する
    def test_string_total_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"interval": 100, "total_steps": "1000"})

    # params が list の時は TypeError になることを確認する
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([100, 1000])


if __name__ == "__main__":
    unittest.main()
