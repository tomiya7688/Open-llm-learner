#!/usr/bin/env python3
# 公式カタログの照合（catalog_match）を確かめる試験（U04）。
# {"責務":{"RecipeCatalogTest":"カタログの id と版・arch の食い違い・カタログに無い id を、関数の直接の呼び出しで確かめる"},
#  "処理":["catalog_match を、カタログの id・食い違う arch・未知の id で呼んで照らす"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class RecipeCatalogTest(unittest.TestCase):
    # {"責務":{"test_catalog_id_returns_version":"カタログの id は、arch が合えば版を付けて返すことを確かめる"}}
    def test_catalog_id_returns_version(self):
        self.assertEqual(trainer.catalog_match("rnn-gru-lstm", "lstm"), {"id": "rnn-gru-lstm", "version": 1})

    # {"責務":{"test_mismatched_arch_is_invalid":"カタログの id と arch が食い違うと、入力の誤りになることを確かめる"}}
    def test_mismatched_arch_is_invalid(self):
        with self.assertRaises(trainer.InputError):
            trainer.catalog_match("small-decoder-generator", "lstm")

    # {"責務":{"test_unknown_id_is_not_matched":"カタログに無い id は照合せず None を返すことを確かめる"}}
    def test_unknown_id_is_not_matched(self):
        self.assertIsNone(trainer.catalog_match("lm-my-own-v1", "transformer"))
        self.assertIsNone(trainer.catalog_match(None, "transformer"))


if __name__ == "__main__":
    unittest.main()
