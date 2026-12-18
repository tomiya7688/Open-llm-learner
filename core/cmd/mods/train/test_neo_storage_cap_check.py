import unittest

from neo_storage_cap_check import neo_storage_cap_check


class TestNeoStorageCapCheck(unittest.TestCase):
    # 正常系: 上限以下（同値を含む）は ok
    def test_within_cap(self):
        self.assertEqual(neo_storage_cap_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_storage_cap_check(100, 100), {"ok": True, "problems": []})

    # 正常系: 上限超過は problems に「保存の上限超過」
    def test_over_cap(self):
        self.assertEqual(
            neo_storage_cap_check(101, 100),
            {"ok": False, "problems": ["保存の上限超過"]},
        )

    # 異常系: bool と非整数は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_storage_cap_check(True, 1)
        with self.assertRaises(TypeError):
            neo_storage_cap_check(1, 1.0)
        with self.assertRaises(TypeError):
            neo_storage_cap_check(1, False)

    # 異常系: 合計が負、または上限が 1 未満は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            neo_storage_cap_check(-1, 1)
        with self.assertRaises(ValueError):
            neo_storage_cap_check(0, 0)


if __name__ == "__main__":
    unittest.main()
