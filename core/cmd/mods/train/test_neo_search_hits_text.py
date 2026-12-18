# 判断: 純粋関数。副作用なし。
import unittest

from neo_search_hits_text import neo_search_hits_text


class TestNeoSearchHitsText(unittest.TestCase):
    # 正常系: 1 件以上は「N 件見つかった」
    def test_normal(self):
        self.assertEqual(neo_search_hits_text(1), "1 件見つかった")
        self.assertEqual(neo_search_hits_text(42), "42 件見つかった")

    # 境界: 0 は「見つからなかった」、-1 は ValueError
    def test_boundary(self):
        self.assertEqual(neo_search_hits_text(0), "見つからなかった")
        with self.assertRaises(ValueError):
            neo_search_hits_text(-1)

    # 型エラー: float・str・None・bool は TypeError
    def test_type_error(self):
        for bad in (1.0, "3", None, True, False):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_search_hits_text(bad)


if __name__ == "__main__":
    unittest.main()
