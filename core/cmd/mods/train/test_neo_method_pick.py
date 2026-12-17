import unittest

from neo_method_pick import pick_method


class PickMethodTest(unittest.TestCase):
    # 正常系: 最大スコアの選択と同点時の先頭選択を確認する

    def test_picks_highest_score(self):
        candidates = [
            {"name": "A法", "score": 0.4},
            {"name": "B法", "score": 0.9},
            {"name": "C法", "score": 0.7},
        ]
        self.assertEqual(pick_method(candidates), "B法")

    def test_tie_returns_first(self):
        candidates = [
            {"name": "A法", "score": 1},
            {"name": "B法", "score": 1.0},
        ]
        self.assertEqual(pick_method(candidates), "A法")

    # 拒否系: 空リスト・不正要素・型違いを確認する

    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            pick_method([])

    def test_rejects_invalid_elements(self):
        with self.assertRaises(ValueError):
            pick_method([{"name": "", "score": 1.0}])
        with self.assertRaises(ValueError):
            pick_method([{"name": "A法", "score": float("nan")}])
        with self.assertRaises(ValueError):
            pick_method([{"name": "A法", "score": True}])

    def test_rejects_non_list(self):
        with self.assertRaises(TypeError):
            pick_method({"name": "A法", "score": 1.0})


if __name__ == "__main__":
    unittest.main()
