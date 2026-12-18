import unittest

from neo_disk_io_warn_check import neo_disk_io_warn_check


class NeoDiskIoWarnCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok、超えたら問題を返すことを確認する

    def test_ok_when_at_or_below_limit(self):
        self.assertEqual(neo_disk_io_warn_check(10.0, 50.0), {"ok": True, "problems": []})
        self.assertEqual(neo_disk_io_warn_check(50.0, 50.0), {"ok": True, "problems": []})
        self.assertEqual(neo_disk_io_warn_check(0, 1), {"ok": True, "problems": []})

    def test_warns_when_above_limit(self):
        self.assertEqual(
            neo_disk_io_warn_check(50.5, 50.0),
            {"ok": False, "problems": ["書き込みが多すぎる"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite_write(self):
        with self.assertRaises(ValueError):
            neo_disk_io_warn_check(-1.0, 50.0)
        with self.assertRaises(ValueError):
            neo_disk_io_warn_check(float("nan"), 50.0)

    def test_rejects_zero_or_negative_limit(self):
        with self.assertRaises(ValueError):
            neo_disk_io_warn_check(1.0, 0.0)
        with self.assertRaises(ValueError):
            neo_disk_io_warn_check(1.0, -5.0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_disk_io_warn_check(True, 50.0)
        with self.assertRaises(TypeError):
            neo_disk_io_warn_check(1.0, "50")


if __name__ == "__main__":
    unittest.main()
