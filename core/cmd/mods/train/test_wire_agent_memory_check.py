# wire_agent_memory_check の試験（unittest）。正常系、必須項目の欠落、型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_agent_memory_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["count=4, limit=50 で dict が返ることを確かめる","count の欠落で ValueError になることを確かめる","limit が文字列で ValueError になることを確かめる","params が list で TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_memory_check as wire


class TestWireAgentMemoryCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: count=4, limit=50 で dict が返る
    def test_run_returns_dict_for_valid_params(self):
        result = wire.run({"count": 4, "limit": 50})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # count が無い時は ValueError にする
    def test_run_rejects_missing_count(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 50})

    # limit が文字列の時は ValueError にする
    def test_run_rejects_string_limit(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 4, "limit": "50"})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run([("count", 4), ("limit", 50)])


if __name__ == "__main__":
    unittest.main()
