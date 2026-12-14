# 学習データの種類の絞り込み（dataset_kinds）が table と subtitle を受け付けることの試験（U1603 の修正）。
import unittest

import trainer


class DatasetKindsTableTest(unittest.TestCase):
    # {"責務":{"test_table_and_subtitle_are_allowed":"table と subtitle の絞り込みは受け付け、知らない種類は拒否する"}}
    def test_table_and_subtitle_are_allowed(self):
        self.assertEqual(trainer.dataset_kinds({"dataset_kinds": ["table", "subtitle"]}), {"table", "subtitle"})
        with self.assertRaises(Exception):
            trainer.dataset_kinds({"dataset_kinds": ["spreadsheet"]})


if __name__ == "__main__":
    unittest.main()
