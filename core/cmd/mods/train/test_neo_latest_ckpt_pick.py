import json
import pathlib
import unittest

from neo_latest_ckpt_pick import neo_latest_ckpt_pick


class 正常系(unittest.TestCase):
    def test_1件なら_その値(self):
        self.assertEqual(neo_latest_ckpt_pick([300]), 300)

    def test_昇順の一覧から最大値(self):
        self.assertEqual(neo_latest_ckpt_pick([100, 200, 300]), 300)

    def test_降順の一覧から最大値(self):
        self.assertEqual(neo_latest_ckpt_pick([300, 200, 100]), 300)

    def test_順不同の一覧から最大値(self):
        self.assertEqual(neo_latest_ckpt_pick([50, 900, 10, 400]), 900)

    def test_負の値も比較できる(self):
        self.assertEqual(neo_latest_ckpt_pick([-9, -2, -7]), -2)

    def test_重複があっても最大値(self):
        self.assertEqual(neo_latest_ckpt_pick([9, 9, 7]), 9)

    def test_元の一覧は変わらない(self):
        steps = [3, 1, 2]
        neo_latest_ckpt_pick(steps)
        self.assertEqual(steps, [3, 1, 2])

    def test_判断コメントの_JSON_が解析できる(self):
        # 宣言直前の JSON 風コメントの行から「# 」を外して解析できることを確かめる
        source = pathlib.Path(__file__).with_name("neo_latest_ckpt_pick.py").read_text(encoding="utf-8")
        lines = source.splitlines()
        idx = lines.index("def neo_latest_ckpt_pick(steps: list[int]) -> int:")
        comment = lines[idx - 1]
        self.assertTrue(comment.startswith("# {"))
        self.assertIn("責務", json.loads(comment[2:]))


class 異常系(unittest.TestCase):
    def test_空の一覧は_ValueError(self):
        with self.assertRaises(ValueError):
            neo_latest_ckpt_pick([])

    def test_tuple_は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_latest_ckpt_pick((1, 2))

    def test_None_は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_latest_ckpt_pick(None)

    def test_要素が文字列なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_latest_ckpt_pick([1, "2"])

    def test_要素が浮動小数なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_latest_ckpt_pick([1.5, 2])

    def test_要素が_bool_なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_latest_ckpt_pick([False, 2])

    def test_文字列は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_latest_ckpt_pick("123")

    def test_要素に_None_があれば_TypeError(self):
        with self.assertRaises(TypeError):
            neo_latest_ckpt_pick([None])


if __name__ == "__main__":
    unittest.main()
