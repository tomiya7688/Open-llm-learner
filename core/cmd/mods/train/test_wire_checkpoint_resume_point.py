# wire_checkpoint_resume_point.run の試験。neo_checkpoint_plan.resume_point の要素は正の整数（step）の昇順リスト。
# {"責務":{"テスト":"run の正常系（dict を返す）と、必須項目・型・params の型の異常系（ValueError / TypeError）を確かめる"},
#  "処理":["正常系: checkpoints=[10, 20], wanted_step=20 で dict が返ることを確かめる","異常系: checkpoints が無い時 ValueError","異常系: wanted_step が文字列の時 ValueError","異常系: params が list の時 TypeError"],
#  "引数":{"なし":"unittest から実行する"},
#  "戻り値":{"型":"なし","内容":"unittest の結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest の失敗として報告される"}}
import unittest

from wire_checkpoint_resume_point import run


# {"責務":{"テストケース":"run の正常系と異常系を確かめる"},"処理":["各テストで独立した params を作る","期待する例外・戻り値を assert する"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"各テストの失敗は unittest が報告する"}}
class WireCheckpointResumePointTest(unittest.TestCase):
    # 正常系: 希望の step がチェックポイントに一致したら、その step を resume に入れた dict が返る
    def test_returns_dict_with_resume(self):
        result = run({"checkpoints": [10, 20], "wanted_step": 20})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"resume": 20})

    # 異常系: checkpoints が無い時は ValueError
    def test_missing_checkpoints_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"wanted_step": 20})

    # 異常系: wanted_step が文字列の時は ValueError
    def test_string_wanted_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"checkpoints": [10, 20], "wanted_step": "20"})

    # 異常系: params が list の時は TypeError
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([{"checkpoints": [10, 20], "wanted_step": 20}])


if __name__ == "__main__":
    unittest.main()
