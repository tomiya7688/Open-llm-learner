# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_offload_hint_text import neo_chat_offload_hint_text


class TestNeoChatOffloadHintText(unittest.TestCase):
    # 正常系: 空きが必要量以上なら VRAM 内、足りなければ CPU への退避
    def test_normal(self):
        self.assertEqual(neo_chat_offload_hint_text(8.0, 6.0), "VRAM 内で動く")
        self.assertEqual(neo_chat_offload_hint_text(4.0, 6.5), "一部を CPU へ退避")

    # 境界: 空きと必要が等しければ VRAM 内で動く、0 同士も同じ
    def test_boundary(self):
        self.assertEqual(neo_chat_offload_hint_text(6.0, 6.0), "VRAM 内で動く")
        self.assertEqual(neo_chat_offload_hint_text(0.0, 0.0), "VRAM 内で動く")
        self.assertEqual(neo_chat_offload_hint_text(0.0, 0.1), "一部を CPU へ退避")

    # 型エラーと値エラー: bool・文字列は TypeError、負と NaN は ValueError
    def test_type_and_value_errors(self):
        with self.assertRaises(TypeError):
            neo_chat_offload_hint_text(True, 1.0)
        with self.assertRaises(TypeError):
            neo_chat_offload_hint_text(1.0, "6")
        with self.assertRaises(ValueError):
            neo_chat_offload_hint_text(-1.0, 1.0)
        with self.assertRaises(ValueError):
            neo_chat_offload_hint_text(float("nan"), 1.0)


if __name__ == "__main__":
    unittest.main()
