# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_unload_reason_label import neo_chat_unload_reason_label


class NeoChatUnloadReasonLabelTest(unittest.TestCase):
    # 正常系: 3 種類の理由をそれぞれの文言にする
    def test_labels(self):
        self.assertEqual(neo_chat_unload_reason_label("idle"), "しばらく使っていない")
        self.assertEqual(neo_chat_unload_reason_label("memory"), "メモリ不足")
        self.assertEqual(neo_chat_unload_reason_label("manual"), "手動")

    # 境界: 表に無い文字列や大文字違い、空文字は ValueError
    def test_unknown_raises(self):
        for reason in ["", "IDLE", "timeout", " idle"]:
            with self.assertRaises(ValueError):
                neo_chat_unload_reason_label(reason)

    # 型エラー: None、int、bytes は TypeError
    def test_type_error(self):
        for reason in [None, 1, b"idle"]:
            with self.assertRaises(TypeError):
                neo_chat_unload_reason_label(reason)


if __name__ == "__main__":
    unittest.main()
