import json
import pathlib
import unittest

from neo_save_interval_text import neo_save_interval_text


class 正常系(unittest.TestCase):
    def test_間隔1は1ステップごと(self):
        self.assertEqual(neo_save_interval_text(1), "1 ステップごとに保存")

    def test_間隔100(self):
        self.assertEqual(neo_save_interval_text(100), "100 ステップごとに保存")

    def test_間隔500(self):
        self.assertEqual(neo_save_interval_text(500), "500 ステップごとに保存")

    def test_大きな間隔(self):
        self.assertEqual(neo_save_interval_text(10000), "10000 ステップごとに保存")

    def test_戻り値は文字列(self):
        self.assertIsInstance(neo_save_interval_text(3), str)

    def test_末尾は保存で終わる(self):
        self.assertTrue(neo_save_interval_text(7).endswith("保存"))

    def test_数字が含まれる(self):
        self.assertIn("25", neo_save_interval_text(25))

    def test_判断コメントの_JSON_が解析できる(self):
        # 宣言直前の JSON 風コメントの行から「# 」を外して解析できることを確かめる
        source = pathlib.Path(__file__).with_name("neo_save_interval_text.py").read_text(encoding="utf-8")
        lines = source.splitlines()
        idx = lines.index("def neo_save_interval_text(interval: int) -> str:")
        comment = lines[idx - 1]
        self.assertTrue(comment.startswith("# {"))
        self.assertIn("責務", json.loads(comment[2:]))


class 異常系(unittest.TestCase):
    def test_0は_ValueError(self):
        with self.assertRaises(ValueError):
            neo_save_interval_text(0)

    def test_負数は_ValueError(self):
        with self.assertRaises(ValueError):
            neo_save_interval_text(-5)

    def test_文字列は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_save_interval_text("10")

    def test_bool_は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_save_interval_text(True)

    def test_浮動小数は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_save_interval_text(10.0)

    def test_None_は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_save_interval_text(None)

    def test_リストは_TypeError(self):
        with self.assertRaises(TypeError):
            neo_save_interval_text([10])

    def test_bool_False_は_TypeError(self):
        with self.assertRaises(TypeError):
            neo_save_interval_text(False)


if __name__ == "__main__":
    unittest.main()
