# wire_agent_memory_scope_check の run を確かめる単体試験。
# {"責務":{"module":"run の正常系（dict 結果）と、params・scope の異常系（TypeError・ValueError）を確かめる"},
#  "処理":["scope=project で ok を含む dict が返ることを確かめる","scope 無し・数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果で判定する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待と異なる時に unittest が失敗として報告する"}}
import unittest

from wire_agent_memory_scope_check import run


# {"責務":"wire_agent_memory_scope_check の run の振る舞いを確かめる","処理":"正常系と異常系の入力を run に渡し、結果や例外を確かめる","引数":{"なし":"unittest が生成する"},"戻り値":{"型":"なし","内容":"テストメソッドの集まり"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireAgentMemoryScopeCheck(unittest.TestCase):
    # 有効な scope を渡すと dict が返る
    def test_project_scope_returns_dict(self):
        result = run({"scope": "project"})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # scope が無い時は ValueError
    def test_missing_scope_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # scope が数値の時は ValueError
    def test_numeric_scope_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"scope": 1})

    # params が list の時は TypeError
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
