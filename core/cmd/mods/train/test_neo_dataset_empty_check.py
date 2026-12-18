import unittest

from neo_dataset_empty_check import neo_dataset_empty_check


class NeoDatasetEmptyCheckTest(unittest.TestCase):
    # 正常系: 1 行以上なら ok になる
    def test_ok_when_rows_exist(self):
        self.assertEqual(neo_dataset_empty_check(1), {"ok": True, "problems": []})
        self.assertEqual(neo_dataset_empty_check(1000), {"ok": True, "problems": []})

    # 境界: 0 は問題「データが空」になり、負は ValueError
    def test_boundary(self):
        self.assertEqual(neo_dataset_empty_check(0), {"ok": False, "problems": ["データが空"]})
        with self.assertRaises(ValueError):
            neo_dataset_empty_check(-1)

    # 型エラー: int 以外と bool は TypeError
    def test_type_error(self):
        for bad in (1.0, "1", None, True):
            with self.assertRaises(TypeError):
                neo_dataset_empty_check(bad)


if __name__ == "__main__":
    unittest.main()
