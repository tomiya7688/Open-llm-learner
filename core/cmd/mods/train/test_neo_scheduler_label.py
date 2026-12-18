import unittest

from neo_scheduler_label import neo_scheduler_label


class SchedulerLabelTest(unittest.TestCase):
    # 正常系: 3 種類の変え方が仕様どおりの表示名になることを確認する

    def test_known_kinds_map_to_labels(self):
        self.assertEqual(neo_scheduler_label("constant"), "一定")
        self.assertEqual(neo_scheduler_label("linear"), "直線的に減らす")
        self.assertEqual(neo_scheduler_label("cosine"), "コサインで減らす")

    # 範囲境界: 表に無い値（大文字や空文字を含む）は ValueError を確認する

    def test_unknown_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_scheduler_label("step")
        with self.assertRaises(ValueError):
            neo_scheduler_label("")
        with self.assertRaises(ValueError):
            neo_scheduler_label("Linear")

    # 型エラー: str 以外を確認する

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_scheduler_label(None)
        with self.assertRaises(TypeError):
            neo_scheduler_label(1)
        with self.assertRaises(TypeError):
            neo_scheduler_label(True)


if __name__ == "__main__":
    unittest.main()
