import unittest

from neo_backup_name_text import neo_backup_name_text


class NeoBackupNameTextTest(unittest.TestCase):
    # 正常系: 「backup-ステップ-日時」の形になることを確認する

    def test_basic_name(self):
        self.assertEqual(neo_backup_name_text(3, "20260101120000"), "backup-3-20260101120000")

    def test_step_zero_and_all_zero_stamp(self):
        self.assertEqual(neo_backup_name_text(0, "00000000000000"), "backup-0-00000000000000")

    def test_late_night_stamp(self):
        self.assertEqual(neo_backup_name_text(12, "19991231235959"), "backup-12-19991231235959")

    def test_leap_day_stamp(self):
        self.assertEqual(neo_backup_name_text(1, "20280229000000"), "backup-1-20280229000000")

    def test_large_step(self):
        self.assertEqual(neo_backup_name_text(100, "20250704101010"), "backup-100-20250704101010")

    def test_step_seven(self):
        self.assertEqual(neo_backup_name_text(7, "20261218093000"), "backup-7-20261218093000")

    def test_result_is_str(self):
        self.assertIsInstance(neo_backup_name_text(2, "20260102030405"), str)

    def test_stamp_is_kept_as_is(self):
        self.assertTrue(neo_backup_name_text(5, "20260505050505").endswith("-20260505050505"))

    # 異常系: 範囲外、桁や文字の不正、型違いを確認する

    def test_rejects_negative_step(self):
        with self.assertRaises(ValueError):
            neo_backup_name_text(-1, "20260101120000")

    def test_rejects_13_digits(self):
        with self.assertRaises(ValueError):
            neo_backup_name_text(0, "2026010112000")

    def test_rejects_15_digits(self):
        with self.assertRaises(ValueError):
            neo_backup_name_text(0, "202601011200000")

    def test_rejects_separator_in_stamp(self):
        with self.assertRaises(ValueError):
            neo_backup_name_text(0, "2026-01-01 12:")

    def test_rejects_fullwidth_digits(self):
        with self.assertRaises(ValueError):
            neo_backup_name_text(0, "２０２６０１０１１２０００")

    def test_rejects_empty_stamp(self):
        with self.assertRaises(ValueError):
            neo_backup_name_text(0, "")

    def test_rejects_bool_step(self):
        with self.assertRaises(TypeError):
            neo_backup_name_text(True, "20260101120000")

    def test_rejects_float_step(self):
        with self.assertRaises(TypeError):
            neo_backup_name_text(1.0, "20260101120000")

    def test_rejects_int_stamp(self):
        with self.assertRaises(TypeError):
            neo_backup_name_text(0, 20260101120000)

    def test_rejects_str_step(self):
        with self.assertRaises(TypeError):
            neo_backup_name_text("1", "20260101120000")


if __name__ == "__main__":
    unittest.main()
