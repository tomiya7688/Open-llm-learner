import unittest

from code_fence_extract import code_fence_extract


class TestCodeFenceExtract(unittest.TestCase):
    # 正常な例: 言語名と本文を、閉じられたブロックとして取り出す
    def test_normal(self):
        result = code_fence_extract("説明\n```python\nprint(1)\n```\n後の文\n")
        self.assertIsInstance(result, dict)
        self.assertEqual(
            result["blocks"],
            [{"lang": "python", "body": "print(1)", "closed": True}],
        )

    # 壊れた例: 閉じられない囲みは closed を false にし、末尾までを本文にする。
    # 開きと違う記号の行は閉じにしない
    def test_broken(self):
        unclosed = code_fence_extract('```json\n{"a": 1}\n')
        self.assertEqual(
            unclosed["blocks"],
            [{"lang": "json", "body": '{"a": 1}', "closed": False}],
        )

        mismatch = code_fence_extract("~~~\nx\n```\ny\n~~~")
        self.assertEqual(
            mismatch["blocks"],
            [{"lang": "", "body": "x\n```\ny", "closed": True}],
        )

    # 空の入力: ブロックがない
    def test_empty(self):
        self.assertEqual(code_fence_extract(""), {"blocks": []})

    # 型の検査: 文字列以外は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            code_fence_extract(None)


if __name__ == "__main__":
    unittest.main()
