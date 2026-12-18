import unittest

from neo_run_note_check import neo_run_note_check


class NeoRunNoteCheckTest(unittest.TestCase):
    # 正常系と範囲境界: 500 字までは ok、501 字からは NG になることを確認する

    def test_short_note_is_ok(self):
        self.assertEqual(neo_run_note_check("短い覚え書き"), {"ok": True, "problems": []})

    def test_boundary_500_is_ok_and_501_is_ng(self):
        self.assertTrue(neo_run_note_check("a" * 500)["ok"])
        self.assertEqual(
            neo_run_note_check("a" * 501),
            {"ok": False, "problems": ["覚え書きが長すぎる"]},
        )

    # 型エラー: str 以外を拒否することを確認する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_run_note_check(500)
        with self.assertRaises(TypeError):
            neo_run_note_check(None)
