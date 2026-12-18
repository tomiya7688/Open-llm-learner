import unittest

from neo_storage_free_check_u9115 import neo_storage_free_check_u9115


class NeoStorageFreeCheckU9115Test(unittest.TestCase):
    # 正常系: 空き容量が必要量より多ければ ok
    def test_ok_when_free_exceeds_need(self):
        self.assertEqual(neo_storage_free_check_u9115(2000, 1000), {"ok": True, "problems": []})

    # 境界: 空き容量と必要量が同じなら ok
    def test_ok_when_equal(self):
        self.assertTrue(neo_storage_free_check_u9115(1000, 1000)["ok"])

    # 境界: 1 バイト足りなければ問題
    def test_problem_when_one_byte_short(self):
        self.assertEqual(
            neo_storage_free_check_u9115(999, 1000),
            {"ok": False, "problems": ["容量が足りない"]},
        )

    # 境界: 必要量が 0 なら空きが 0 でも ok
    def test_zero_need_is_ok(self):
        self.assertTrue(neo_storage_free_check_u9115(0, 0)["ok"])

    # 型エラー: bool は int として扱わない
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_storage_free_check_u9115(True, 1)
        with self.assertRaises(TypeError):
            neo_storage_free_check_u9115(1, False)

    # 型エラー: float や str は TypeError
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_storage_free_check_u9115(1.0, 1)
        with self.assertRaises(TypeError):
            neo_storage_free_check_u9115(1, "1")

    # 範囲外: 負のバイト数は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_storage_free_check_u9115(-1, 0)
        with self.assertRaises(ValueError):
            neo_storage_free_check_u9115(0, -1)


if __name__ == "__main__":
    unittest.main()
