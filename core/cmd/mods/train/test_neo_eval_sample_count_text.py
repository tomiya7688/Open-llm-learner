import json
import os
import unittest

from neo_eval_sample_count_text import neo_eval_sample_count_text


class NeoEvalSampleCountTextTest(unittest.TestCase):
    # 0 件のときは「評価なし」を返すことを確かめる。
    def test_zero_returns_no_evaluation_text(self):
        self.assertEqual(neo_eval_sample_count_text(0), "評価なし")

    # 1 件以上のときは「評価 N 件」を返すことを確かめる。
    def test_positive_counts_return_count_text(self):
        self.assertEqual(neo_eval_sample_count_text(1), "評価 1 件")
        self.assertEqual(neo_eval_sample_count_text(128), "評価 128 件")

    # int 以外と bool を TypeError で拒否することを確かめる。
    def test_non_int_raises_type_error(self):
        for bad in (True, False, 1.0, "3", None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_eval_sample_count_text(bad)

    # 0 未満を ValueError で拒否することを確かめる。
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_eval_sample_count_text(-1)

    # 公開関数直前の JSON 風コメントが json.loads で読めることを確かめる。
    def test_json_like_comment_is_valid_json(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "neo_eval_sample_count_text.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        idx = lines.index("def neo_eval_sample_count_text(count):")
        comment = lines[idx - 1]
        self.assertTrue(comment.startswith("# {"))
        data = json.loads(comment[1:].strip())
        for key in ("責務", "処理", "引数", "戻り値", "エラー"):
            self.assertIn(key, data)


if __name__ == "__main__":
    unittest.main()
