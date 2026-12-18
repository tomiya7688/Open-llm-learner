import unittest

from neo_auto_tune_label import neo_auto_tune_label


class NeoAutoTuneLabelTest(unittest.TestCase):
    # 正常系: 三つの段階がそれぞれの表示名になることを確認する

    def test_maps_each_mode_to_label(self):
        self.assertEqual(neo_auto_tune_label("off"), "手動")
        self.assertEqual(neo_auto_tune_label("light"), "軽い自動調整")
        self.assertEqual(neo_auto_tune_label("full"), "全自動調整")

    # 拒否系: 未知の段階と型違いを確認する

    def test_rejects_unknown_mode(self):
        for mode in ["", "Off", "auto", "full "]:
            with self.subTest(mode=mode):
                with self.assertRaises(ValueError):
                    neo_auto_tune_label(mode)

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_auto_tune_label(None)


if __name__ == "__main__":
    unittest.main()
