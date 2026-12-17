import unittest

from mixed_script_warning import mixed_script_warning


class TestMixedScriptWarning(unittest.TestCase):
    # 正常な例: 日本語とラテン文字が両方とも20%以上なら mixed の警告を出す
    def test_normal(self):
        result = mixed_script_warning("日本語です。English")
        self.assertIsInstance(result, dict)
        self.assertTrue(result["warning"])
        self.assertEqual(result["verdict"], "mixed")
        self.assertEqual(result["families"], {"ja": 5, "latin": 7})

    # 壊れた例（少数の混入）: ラテン文字が1字だけなら single とし、警告しない
    def test_broken(self):
        result = mixed_script_warning("日本語の文章です。a")
        self.assertFalse(result["warning"])
        self.assertEqual(result["verdict"], "single")
        self.assertEqual(result["families"], {"ja": 8, "latin": 1})

    # 空の入力: 数える文字がなければ empty で警告なし
    def test_empty(self):
        for text in ("", "123 !?"):
            result = mixed_script_warning(text)
            self.assertFalse(result["warning"])
            self.assertEqual(result["verdict"], "empty")
            self.assertEqual(result["reason"], "数える文字がありません")

    # 型の検査: 文字列以外は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            mixed_script_warning(None)


if __name__ == "__main__":
    unittest.main()
