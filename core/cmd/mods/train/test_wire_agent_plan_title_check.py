# 計画タイトル確認の薄い層（wire_agent_plan_title_check）の試験。
# {"責務":{"module":"run の入力検査と、neo_agent_plan_title_check の結果の受け渡しを確かめる"},
#  "処理":["正常な title で dict が返ることを確かめる","title 無し・数値の title で ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest のテストケースを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest の失敗として報告される"}}
import unittest

from wire_agent_plan_title_check import run


# {"責務":"wire_agent_plan_title_check.run の入出力の規格を確かめる","処理":["正常系で dict を確かめる","異常系で例外の型を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"テスト結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"各テストの失敗は unittest が報告する"}}
class WireAgentPlanTitleCheckTest(unittest.TestCase):
    # 正常な title を渡すと、結果が dict で返ることを確かめる
    def test_returns_dict_for_valid_title(self):
        result = run({"title": "資料の要約"})
        self.assertIsInstance(result, dict)

    # title が無い params は ValueError になることを確かめる
    def test_missing_title_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # title が数値の時は ValueError になることを確かめる
    def test_non_string_title_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"title": 123})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
