import json
import pathlib
import unittest

from neo_ckpt_prune_plan import neo_ckpt_prune_plan


class 正常系(unittest.TestCase):
    def test_件数が_keep_以下なら削除対象なし(self):
        self.assertEqual(neo_ckpt_prune_plan([100, 200], 2), [])

    def test_keep_1で古い方を削除(self):
        self.assertEqual(neo_ckpt_prune_plan([100, 200, 300], 1), [100, 200])

    def test_新しい順に残し削除は昇順(self):
        self.assertEqual(neo_ckpt_prune_plan([500, 100, 400, 200, 300], 2), [100, 200, 300])

    def test_順不同でも正しく判定(self):
        self.assertEqual(neo_ckpt_prune_plan([3, 1, 2, 4], 3), [1])

    def test_空の一覧は削除対象なし(self):
        self.assertEqual(neo_ckpt_prune_plan([], 3), [])

    def test_元の一覧は変わらない(self):
        steps = [30, 10, 20]
        neo_ckpt_prune_plan(steps, 1)
        self.assertEqual(steps, [30, 10, 20])

    def test_1件で_keep_1なら削除なし(self):
        self.assertEqual(neo_ckpt_prune_plan([42], 1), [])

    def test_判断コメントの_JSON_が解析できる(self):
        # 宣言直前の JSON 風コメントの行から「# 」を外して解析できることを確かめる
        source = pathlib.Path(__file__).with_name("neo_ckpt_prune_plan.py").read_text(encoding="utf-8")
        lines = source.splitlines()
        idx = lines.index("def neo_ckpt_prune_plan(steps: list[int], keep: int) -> list[int]:")
        comment = lines[idx - 1]
        self.assertTrue(comment.startswith("# {"))
        self.assertIn("責務", json.loads(comment[2:]))


class 異常系(unittest.TestCase):
    def test_keep_0は_ValueError(self):
        with self.assertRaises(ValueError):
            neo_ckpt_prune_plan([1, 2], 0)

    def test_keep_負は_ValueError(self):
        with self.assertRaises(ValueError):
            neo_ckpt_prune_plan([1, 2], -1)

    def test_keep_が_bool_なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_prune_plan([1, 2], True)

    def test_keep_が文字列なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_prune_plan([1, 2], "1")

    def test_steps_が_None_なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_prune_plan(None, 1)

    def test_要素が文字列なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_prune_plan([1, "2"], 1)

    def test_要素が_bool_なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_prune_plan([True, 2], 1)

    def test_keep_が浮動小数なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_prune_plan([1, 2], 1.0)


if __name__ == "__main__":
    unittest.main()
