# 判断: 純粋関数。副作用なし。
# neo_footnote_count_check（U9073）の試験。正常系・境界・型エラーを確かめる。
import unittest

from neo_footnote_count_check import neo_footnote_count_check


class TestNeoFootnoteCountCheck(unittest.TestCase):
    # 正常系: 件数が上限より少なければ ok
    def test_normal(self):
        self.assertEqual(neo_footnote_count_check(2, 5), {"ok": True, "problems": []})

    # 境界: 件数と上限が同じなら ok、一つ超えたら problems に入る
    def test_boundary(self):
        self.assertTrue(neo_footnote_count_check(0, 1)["ok"])
        self.assertTrue(neo_footnote_count_check(3, 3)["ok"])
        self.assertEqual(
            neo_footnote_count_check(4, 3),
            {"ok": False, "problems": ["補足が多すぎる"]},
        )

    # 範囲外: 件数が負、上限が 0 は ValueError
    def test_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_footnote_count_check(-1, 3)
        with self.assertRaises(ValueError):
            neo_footnote_count_check(0, 0)

    # 型エラー: 非 int と bool は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_footnote_count_check(True, 3)
        with self.assertRaises(TypeError):
            neo_footnote_count_check(1, "3")
        with self.assertRaises(TypeError):
            neo_footnote_count_check(1.0, 3)


if __name__ == "__main__":
    unittest.main()
