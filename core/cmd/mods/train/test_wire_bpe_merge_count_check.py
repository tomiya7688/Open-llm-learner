# wire_bpe_merge_count_check の試験（unittest）。正常系、必須項目の欠落、型の誤り、params の不変を確かめる。
# {"責務":{"module":"wire_bpe_merge_count_check.run を標準ライブラリの unittest で確かめる"},
#  "処理":["merge_count=100, vocab_limit=4000 で dict が返ることを確かめる","merge_count が無い時に ValueError になることを確かめる","vocab_limit が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_bpe_merge_count_check as wire


class TestWireBpeMergeCountCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: merge_count=100, vocab_limit=4000 で dict が返る
    def test_run_returns_dict_for_valid_params(self):
        result = wire.run({"merge_count": 100, "vocab_limit": 4000})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # 必須の merge_count が無い時は ValueError にする
    def test_run_without_merge_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"vocab_limit": 4000})

    # vocab_limit が文字列の時は ValueError にする
    def test_run_with_string_vocab_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"merge_count": 100, "vocab_limit": "4000"})

    # params が list の時は TypeError にする
    def test_run_with_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([100, 4000])

    # 渡した params は呼び出し後も変わらない
    def test_run_does_not_mutate_params(self):
        params = {"merge_count": 100, "vocab_limit": 4000}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_bpe_merge_count_check_op")


if __name__ == "__main__":
    unittest.main()
