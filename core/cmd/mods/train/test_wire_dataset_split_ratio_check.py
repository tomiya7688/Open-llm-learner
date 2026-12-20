# wire_dataset_split_ratio_check の試験（unittest）。正常系、必須キーの欠落、型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_dataset_split_ratio_check.run の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常系で戻り値が dict になることを確かめる","test が無い時 ValueError になることを確かめる","valid が文字列の時 ValueError になることを確かめる","params が list の時 TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_dataset_split_ratio_check as wire


class TestWireDatasetSplitRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0.8・0.1・0.1 の割合で戻り値が dict になる
    def test_run_returns_dict_for_valid_ratios(self):
        result = wire.run({"train": 0.8, "valid": 0.1, "test": 0.1})
        self.assertIsInstance(result, dict)

    # test が無い時は ValueError にする
    def test_run_rejects_missing_test_key(self):
        with self.assertRaises(ValueError):
            wire.run({"train": 0.8, "valid": 0.1})

    # valid が文字列の時は ValueError にする
    def test_run_rejects_string_valid(self):
        with self.assertRaises(ValueError):
            wire.run({"train": 0.8, "valid": "0.1", "test": 0.1})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run([0.8, 0.1, 0.1])


if __name__ == "__main__":
    unittest.main()
