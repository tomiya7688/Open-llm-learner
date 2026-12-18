import json
import pathlib
import unittest

from neo_ckpt_count_check import neo_ckpt_count_check


class 正常系(unittest.TestCase):
    def test_件数が上限より少なければ_ok(self):
        self.assertEqual(neo_ckpt_count_check(2, 5), {"ok": True, "problems": []})

    def test_件数が上限ちょうどなら_ok(self):
        self.assertEqual(neo_ckpt_count_check(5, 5), {"ok": True, "problems": []})

    def test_件数0は上限1以上で_ok(self):
        self.assertTrue(neo_ckpt_count_check(0, 1)["ok"])

    def test_件数1で上限1なら_ok(self):
        self.assertTrue(neo_ckpt_count_check(1, 1)["ok"])

    def test_大きな値でも比較できる(self):
        self.assertTrue(neo_ckpt_count_check(1000, 1000)["ok"])

    def test_上限超過で_ok_が_False(self):
        self.assertFalse(neo_ckpt_count_check(6, 5)["ok"])

    def test_上限超過時は問題が1件入る(self):
        result = neo_ckpt_count_check(6, 5)
        self.assertEqual(len(result["problems"]), 1)

    def test_判断コメントの_JSON_が解析できる(self):
        # 宣言直前の JSON 風コメントの行から「# 」を外して解析できることを確かめる
        source = pathlib.Path(__file__).with_name("neo_ckpt_count_check.py").read_text(encoding="utf-8")
        lines = source.splitlines()
        idx = lines.index("def neo_ckpt_count_check(count: int, limit: int) -> dict:")
        comment = lines[idx - 1]
        self.assertTrue(comment.startswith("# {"))
        self.assertIn("責務", json.loads(comment[2:]))


class 異常系(unittest.TestCase):
    def test_count_が文字列なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_count_check("2", 5)

    def test_limit_が文字列なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_count_check(2, "5")

    def test_count_が_bool_なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_count_check(True, 5)

    def test_limit_が_bool_なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_count_check(2, False)

    def test_count_が浮動小数なら_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_count_check(2.0, 5)

    def test_count_が負なら_ValueError(self):
        with self.assertRaises(ValueError):
            neo_ckpt_count_check(-1, 5)

    def test_limit_が0なら_ValueError(self):
        with self.assertRaises(ValueError):
            neo_ckpt_count_check(0, 0)

    def test_limit_が負なら_ValueError(self):
        with self.assertRaises(ValueError):
            neo_ckpt_count_check(1, -3)

    def test_None_は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_ckpt_count_check(None, 5)


if __name__ == "__main__":
    unittest.main()
