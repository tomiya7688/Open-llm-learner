# wire_agent_error_check の試験（unittest）。正常系（例外が出ないこと）と、kind・params の型の誤りを確かめる。
# {"責務":{"module":"wire_agent_error_check.run の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["kind=\"timeout\" で例外なく戻り値が返ることを確かめる","kind が無い時に ValueError になることを確かめる","kind が数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_error_check as wire


class TestWireAgentErrorCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: kind="timeout" で例外なく戻り値が返る
    def test_run_returns_result_for_timeout(self):
        result = wire.run({"kind": "timeout"})
        self.assertIsNotNone(result)
        self.assertIsInstance(result, dict)

    # kind が無い時は ValueError にする
    def test_run_rejects_missing_kind(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # kind が数値の時は ValueError にする
    def test_run_rejects_numeric_kind(self):
        with self.assertRaises(ValueError):
            wire.run({"kind": 1})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run(["timeout"])


if __name__ == "__main__":
    unittest.main()
