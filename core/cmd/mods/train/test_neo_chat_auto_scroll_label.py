# 判断: 純粋関数。副作用なし。
# neo_chat_auto_scroll_label の試験。外部への通信・I/O は行わない。
import unittest

from neo_chat_auto_scroll_label import auto_scroll_label


class AutoScrollLabelTest(unittest.TestCase):
    # 真は「有効」、偽は「無効」になることを確かめる。
    def test_bool_maps_to_label(self):
        self.assertEqual(auto_scroll_label(True), "有効")
        self.assertEqual(auto_scroll_label(False), "無効")

    # bool 以外（int の 1 や 0 を含む）は TypeError になることを確かめる。
    def test_non_bool_raises_type_error(self):
        for value in (1, 0, None, "true"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    auto_scroll_label(value)


if __name__ == "__main__":
    unittest.main()
