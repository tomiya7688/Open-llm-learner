import unittest

from neo_export_ready_check import neo_export_ready_check


class NeoExportReadyCheckTest(unittest.TestCase):
    # 正常系: 3 つすべて True のときだけ ok になることを確認する

    def test_all_ready_is_ok(self):
        self.assertEqual(
            neo_export_ready_check(True, True, True),
            {"ok": True, "problems": []},
        )

    # 範囲境界: 足りないものを順番どおりに列挙することを確認する

    def test_lists_missing_items_in_order(self):
        self.assertEqual(
            neo_export_ready_check(False, True, True),
            {"ok": False, "problems": ["重みが未準備"]},
        )
        self.assertEqual(
            neo_export_ready_check(False, False, True),
            {"ok": False, "problems": ["重みが未準備", "設定が未準備"]},
        )
        self.assertEqual(
            neo_export_ready_check(True, False, False),
            {"ok": False, "problems": ["設定が未準備", "語彙が未準備"]},
        )
        self.assertEqual(
            neo_export_ready_check(False, False, False),
            {"ok": False, "problems": ["重みが未準備", "設定が未準備", "語彙が未準備"]},
        )

    # 型エラー: bool 以外は TypeError になることを確認する

    def test_rejects_non_bool_with_type_error(self):
        with self.assertRaises(TypeError):
            neo_export_ready_check(1, True, True)
        with self.assertRaises(TypeError):
            neo_export_ready_check(True, None, True)
        with self.assertRaises(TypeError):
            neo_export_ready_check(True, True, "True")


if __name__ == "__main__":
    unittest.main()
