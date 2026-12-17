# tah_op_args の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"学習の引数の確認、境界の値、型と範囲の問題の一覧、不正な入力を試験する"}}
import unittest

from tah_op_args import check_learn_args


def _valid_args(**overrides):
    # 試験用の正しい引数の辞書を作る（上書きした項目だけ変える）
    base = {"data_dir": "data/train", "steps": 100, "pattern": "MMMW MMMG", "window": 64}
    base.update(overrides)
    return base


class CheckLearnArgsTest(unittest.TestCase):
    # {"責務":{"CheckLearnArgsTest":"check_learn_args の正常・境界・不正な入力を試験する"}}

    # 正常な例: 正しい引数なら ok が True で問題は空
    def test_valid_args_are_ok(self):
        result = check_learn_args(_valid_args())
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界の例: steps の 1 と 1000000 は範囲に入る
    def test_steps_boundaries_are_accepted(self):
        self.assertTrue(check_learn_args(_valid_args(steps=1))["ok"])
        self.assertTrue(check_learn_args(_valid_args(steps=1000000))["ok"])

    # 境界の例: steps が範囲外、window が 0 の時は問題として入る（例外にしない）
    def test_out_of_range_values_become_problems(self):
        result = check_learn_args(_valid_args(steps=1000001, window=0))
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertIn("steps は 1 以上 1000000 以下", result["problems"][0])
        self.assertIn("window は 1 以上", result["problems"][1])

    # 不正な例: 必須のキーが無い、型が違う時は問題の一覧に入る
    def test_missing_and_wrong_types_become_problems(self):
        args = _valid_args(steps="100", pattern=5)
        del args["window"]
        result = check_learn_args(args)
        self.assertFalse(result["ok"])
        joined = "\n".join(result["problems"])
        self.assertIn("steps は整数", joined)
        self.assertIn("pattern は文字列", joined)
        self.assertIn("window がありません", joined)

    # 不正な例: 空の data_dir と bool の window は問題になる
    def test_empty_data_dir_and_bool_window_are_problems(self):
        result = check_learn_args(_valid_args(data_dir="  ", window=True))
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 不正な例: 辞書でない引数は TypeError
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_learn_args(["data_dir"])
