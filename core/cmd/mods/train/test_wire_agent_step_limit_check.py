# wire_agent_step_limit_check.run の振る舞いを確かめる単体試験（unittest）。
# {"責務":{"module":"正常系（dict を返す）と、入力の型・欠落による例外を確かめる"},
#  "処理":["steps=3, limit=10 で戻り値が dict になることを確かめる","steps の欠落で ValueError になることを確かめる","limit が文字列で ValueError になることを確かめる","params が list で TypeError になることを確かめる"],
#  "引数":{"なし":"unittest の実行から呼ばれる"},
#  "戻り値":{"型":"なし","内容":"unittest の結果を標準出力に出す"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from wire_agent_step_limit_check import run


# {"責務":"wire_agent_step_limit_check.run の試験をまとめる","処理":["正常系と異常系の各場合を試験メソッドに分けて確かめる"],"引数":{"なし":"unittest から生成される"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest が報告する"}}
class TestWireAgentStepLimitCheck(unittest.TestCase):
    # 正常な入力で dict が返ることを確かめる
    def test_returns_dict_when_within_limit(self):
        result = run({"steps": 3, "limit": 10})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # steps が無い時は ValueError になることを確かめる
    def test_missing_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"limit": 10})

    # limit が文字列の時は ValueError になることを確かめる
    def test_string_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"steps": 3, "limit": "10"})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([3, 10])


if __name__ == "__main__":
    unittest.main()
