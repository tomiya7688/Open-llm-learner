# wire_agent_resume_check の run の振る舞いを確かめる単体試験。
# {"責務":{"module":"run の正常系（dict の結果）と異常系（ValueError / TypeError）を確かめる"},
#  "処理":["stage=2, total=5 で dict が返ることを確かめる","stage が無い時は ValueError になることを確かめる","total が文字列の時は ValueError になることを確かめる","params が list の時は TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest の失敗として報告される"}}
import unittest

from wire_agent_resume_check import OP_NAME, run


# {"責務":"wire_agent_resume_check.run の試験をまとめる","処理":["正常系は stage=2, total=5 を使う","異常系は不足・型違い・dict 以外を与える"],"引数":{"なし":"unittest が起動する"},"戻り値":{"型":"なし","内容":"各試験の成否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"失敗は unittest が報告する"}}
class TestWireAgentResumeCheck(unittest.TestCase):
    # 操作の名前が規格どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_agent_resume_check_op")

    # stage=2, total=5 で dict が返ることを確かめる
    def test_run_returns_dict(self):
        result = run({"stage": 2, "total": 5})
        self.assertIsInstance(result, dict)

    # params を省略した時は stage と total が無いため ValueError になることを確かめる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            run()

    # stage が無い時は ValueError になることを確かめる
    def test_missing_stage_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"total": 5})

    # total が文字列の時は ValueError になることを確かめる
    def test_total_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"stage": 2, "total": "5"})

    # bool は int として扱わず ValueError になることを確かめる
    def test_bool_stage_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"stage": True, "total": 5})

    # params が list の時は TypeError になることを確かめる
    def test_params_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([2, 5])

    # 与えた params を変更しないことを確かめる
    def test_params_not_mutated(self):
        params = {"stage": 2, "total": 5}
        run(params)
        self.assertEqual(params, {"stage": 2, "total": 5})


if __name__ == "__main__":
    unittest.main()
