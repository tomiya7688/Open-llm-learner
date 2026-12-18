import unittest

from neo_pause_reason_label import neo_pause_reason_label


class NeoPauseReasonLabelTest(unittest.TestCase):
    # 正常系: 4 種類の停止理由が日本語の表示名になることを確認する

    def test_maps_each_reason(self):
        self.assertEqual(neo_pause_reason_label("user"), "利用者の操作")
        self.assertEqual(neo_pause_reason_label("thermal"), "温度が高い")
        self.assertEqual(neo_pause_reason_label("memory"), "メモリ不足")
        self.assertEqual(neo_pause_reason_label("schedule"), "時間帯の外")

    # 拒否系: 表に無い文字列は ValueError、型違いは TypeError になることを確認する

    def test_rejects_unknown_string(self):
        with self.assertRaises(ValueError):
            neo_pause_reason_label("network")
        with self.assertRaises(ValueError):
            neo_pause_reason_label("")

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_pause_reason_label(0)
        with self.assertRaises(TypeError):
            neo_pause_reason_label(None)
        with self.assertRaises(TypeError):
            neo_pause_reason_label(True)


if __name__ == "__main__":
    unittest.main()
