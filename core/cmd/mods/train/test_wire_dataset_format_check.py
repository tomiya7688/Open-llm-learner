# wire_dataset_format_check の試験（unittest）。正常系、fmt の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_dataset_format_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["fmt=jsonl で戻り値が dict になることを確かめる","fmt が無い時と数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_dataset_format_check as wire


class TestWireDatasetFormatCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: fmt=jsonl で戻り値は dict になる
    def test_run_returns_dict_for_jsonl(self):
        result = wire.run({"fmt": "jsonl"})
        self.assertIsInstance(result, dict)

    # fmt が無い時は ValueError にする
    def test_run_raises_value_error_when_fmt_missing(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # fmt が数値の時は ValueError にする
    def test_run_raises_value_error_when_fmt_is_number(self):
        with self.assertRaises(ValueError):
            wire.run({"fmt": 1})

    # params が list の時は TypeError にする
    def test_run_raises_type_error_when_params_is_list(self):
        with self.assertRaises(TypeError):
            wire.run(["fmt", "jsonl"])


if __name__ == "__main__":
    unittest.main()
