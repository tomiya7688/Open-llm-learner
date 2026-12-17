import unittest

from language_mix_plan import language_mix_plan


class LanguageMixPlanTest(unittest.TestCase):
    # 正常な例: 件数に比例した配分と、最小割合による補正を確かめる
    def test_normal_cases(self):
        counts = {"ja": 600, "en": 300, "code": 100}
        result = language_mix_plan(counts, 100, 0.0)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["plan"], {"ja": 60, "en": 30, "code": 10})
        self.assertEqual(result["requested"], 100)
        self.assertEqual(result["allocated"], 100)
        self.assertEqual(result["min_per_language"], 0)

        # 最小件数 20 に届かない code を、超過分の大きい ja から補う
        result = language_mix_plan(counts, 100, 0.2)
        self.assertEqual(result["plan"], {"ja": 50, "en": 30, "code": 20})
        self.assertEqual(result["min_per_language"], 20)
        self.assertEqual(sum(result["plan"].values()), 100)

    # 壊れた例: 型・範囲の違いは例外、最小件数が総数を超える時も ValueError
    def test_broken_cases(self):
        with self.assertRaises(TypeError):
            language_mix_plan({"ja": True}, 10, 0.1)
        with self.assertRaises(TypeError):
            language_mix_plan({"ja": 1.5}, 10, 0.1)
        with self.assertRaises(TypeError):
            language_mix_plan({"ja": 1}, True, 0.1)
        with self.assertRaises(TypeError):
            language_mix_plan({"ja": 1}, 10, True)
        with self.assertRaises(ValueError):
            language_mix_plan({"ja": 1}, 10, float("nan"))
        with self.assertRaises(ValueError):
            language_mix_plan({"ja": -1}, 10, 0.1)
        with self.assertRaises(ValueError):
            language_mix_plan({"ja": 1}, 10, 1.5)
        with self.assertRaises(ValueError):
            language_mix_plan({"ja": 100, "en": 100}, 100, 0.6)

    # 空の入力: 件数の辞書が空、総数が 0、件数が 0 の言語だけの時は配分が 0 になる
    def test_empty_input(self):
        result = language_mix_plan({}, 10, 0.1)
        self.assertEqual(result["plan"], {})
        self.assertEqual(result["allocated"], 0)

        result = language_mix_plan({"ja": 5, "en": 0}, 0, 0.1)
        self.assertEqual(result["plan"], {"ja": 0, "en": 0})
        self.assertEqual(result["allocated"], 0)

        # 利用できる件数より多くは配分しない
        result = language_mix_plan({"ja": 5, "en": 0}, 100, 0.0)
        self.assertEqual(result["plan"], {"ja": 5, "en": 0})
        self.assertEqual(result["allocated"], 5)


if __name__ == "__main__":
    unittest.main()
