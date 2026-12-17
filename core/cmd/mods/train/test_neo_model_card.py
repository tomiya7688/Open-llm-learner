# neo_model_card の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_model_card import card_lines


# {"責務":{"CardLinesTest":"card_lines の 3 行の作成と不正・空の入力を確かめる"},
#  "処理":["正常な入力で 3 行が指定の文言と順で作られることを確かめる","必須鍵の欠けや空文字列、NaN、型違いが正しく扱われることを確かめる"]}
class CardLinesTest(unittest.TestCase):
    # 正常な入力
    def _plan(self):
        return {"tier": "gaming", "layers": "embed,block,head"}

    # 正常な入力
    def _results(self):
        return {"name": "valid", "mean": 0.25}

    # 正常: 3 行が指定の文言と順で作られる（float の平均）
    def test_builds_three_lines_in_order(self):
        lines = card_lines(self._plan(), self._results())
        self.assertEqual(lines, [
            "資源の階層: gaming",
            "層の並び: embed,block,head",
            "評価: valid の平均損失 0.25",
        ])

    # 正常: int の平均も受け付ける。余分な鍵は無視する
    def test_accepts_int_mean_and_ignores_extra_keys(self):
        plan = dict(self._plan(), extra="x")
        results = {"name": "valid", "mean": 3, "other": 1}
        self.assertEqual(card_lines(plan, results)[2], "評価: valid の平均損失 3")

    # 正常: 入力の辞書は変わらない
    def test_does_not_change_inputs(self):
        plan = self._plan()
        results = self._results()
        card_lines(plan, results)
        self.assertEqual(plan, {"tier": "gaming", "layers": "embed,block,head"})
        self.assertEqual(results, {"name": "valid", "mean": 0.25})

    # 不正: 必須鍵が欠けたら ValueError
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            card_lines({"layers": "a"}, self._results())
        with self.assertRaises(ValueError):
            card_lines({"tier": "a"}, self._results())
        with self.assertRaises(ValueError):
            card_lines(self._plan(), {"mean": 1.0})
        with self.assertRaises(ValueError):
            card_lines(self._plan(), {"name": "valid"})

    # 不正: 辞書でない・型が違う値は TypeError（bool の mean を含む）
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            card_lines(["tier"], self._results())
        with self.assertRaises(TypeError):
            card_lines(self._plan(), "valid")
        with self.assertRaises(TypeError):
            card_lines({"tier": 1, "layers": "a"}, self._results())
        with self.assertRaises(TypeError):
            card_lines(self._plan(), {"name": 2, "mean": 1.0})
        with self.assertRaises(TypeError):
            card_lines(self._plan(), {"name": "valid", "mean": "0.1"})
        with self.assertRaises(TypeError):
            card_lines(self._plan(), {"name": "valid", "mean": True})

    # 空・不正な値: 空文字列、NaN、無限大は ValueError
    def test_empty_or_non_finite_raises_value_error(self):
        with self.assertRaises(ValueError):
            card_lines({"tier": "", "layers": "a"}, self._results())
        with self.assertRaises(ValueError):
            card_lines(self._plan(), {"name": "", "mean": 1.0})
        with self.assertRaises(ValueError):
            card_lines(self._plan(), {"name": "valid", "mean": float("nan")})
        with self.assertRaises(ValueError):
            card_lines(self._plan(), {"name": "valid", "mean": float("inf")})


if __name__ == "__main__":
    unittest.main()
