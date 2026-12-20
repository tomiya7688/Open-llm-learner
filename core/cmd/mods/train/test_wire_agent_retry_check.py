# wire_agent_retry_check.run の試験。正常系（dict の結果）と、入力の検査（ValueError・TypeError）を確かめる。
# {"責務":"wire_agent_retry_check.run が規格どおりの結果と例外を返すかを確かめる","処理":["count=1, limit=3 で dict が返ることを確かめる","count 無しで ValueError","limit が文字列で ValueError","params が list で TypeError"],"引数":"なし（unittest から実行される）","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"試験が失敗した時は unittest が報告する"}
import unittest

from wire_agent_retry_check import OP_NAME, run


# {"責務":"wire_agent_retry_check.run の試験をまとめる","処理":["正常系の結果の型と中身を確かめる","入力の不備で規定の例外が出ることを確かめる"],"引数":"なし","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
class TestWireAgentRetryCheck(unittest.TestCase):
    # 操作の名前が規定の値であることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_agent_retry_check_op")

    # count=1, limit=3 では上限未満なので ok が True の dict を返す
    def test_run_returns_dict(self):
        result = run({"count": 1, "limit": 3})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # count が無ければ ValueError
    def test_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"limit": 3})

    # limit が文字列なら ValueError
    def test_string_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"count": 1, "limit": "3"})

    # params が list なら TypeError
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([1, 3])


if __name__ == "__main__":
    unittest.main()
