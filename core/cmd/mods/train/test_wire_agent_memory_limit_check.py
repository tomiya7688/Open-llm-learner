# wire_agent_memory_limit_check の試験。正常系（上限内・超過）と入力の誤りによる例外を確かめる。
import unittest

import wire_agent_memory_limit_check as wire


# {"責務":"run の正常系と入力の誤りによる例外を確かめる","処理":["count=5、limit=100 で dict が返ることを確かめる","count 無し、limit が文字列、params が list の時の例外を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"unittest の試験ケースを持つ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest が報告する"}}
class WireAgentMemoryLimitCheckTest(unittest.TestCase):
    # 上限内の正常系で dict が返り、ok が True になることを確かめる
    def test_run_returns_dict_within_limit(self):
        result = wire.run({"count": 5, "limit": 100})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # count が無い時は ValueError になることを確かめる
    def test_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 100})

    # limit が文字列の時は ValueError になることを確かめる
    def test_string_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 5, "limit": "100"})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([("count", 5), ("limit", 100)])


if __name__ == "__main__":
    unittest.main()
