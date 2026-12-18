import unittest

from neo_image_task_label import neo_image_task_label


class NeoImageTaskLabelTest(unittest.TestCase):
    # 正常系: 3 つの用途の表示名を確認する

    def test_maps_each_task_to_label(self):
        self.assertEqual(neo_image_task_label("describe"), "説明")
        self.assertEqual(neo_image_task_label("generate"), "生成")
        self.assertEqual(neo_image_task_label("edit"), "編集")

    # 範囲境界: 対応表に無い値は ValueError とする

    def test_rejects_unknown_task(self):
        with self.assertRaises(ValueError):
            neo_image_task_label("delete")
        with self.assertRaises(ValueError):
            neo_image_task_label("")

    # 型エラー: str 以外（bool を含む）は TypeError とする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_image_task_label(1)
        with self.assertRaises(TypeError):
            neo_image_task_label(True)


if __name__ == "__main__":
    unittest.main()
