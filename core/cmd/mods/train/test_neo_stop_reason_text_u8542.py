import unittest

from neo_stop_reason_text_u8542 import neo_stop_reason_text_u8542


class NeoStopReasonTextU8542Test(unittest.TestCase):
    # 正常系: 4 語の日本語化を確認する

    def test_end_is_completed(self):
        self.assertEqual(neo_stop_reason_text_u8542("end"), "完了")

    def test_length_is_limit_reached(self):
        self.assertEqual(neo_stop_reason_text_u8542("length"), "上限到達")

    def test_stop_is_stop_instruction(self):
        self.assertEqual(neo_stop_reason_text_u8542("stop"), "停止指示")

    def test_error_is_error_text(self):
        self.assertEqual(neo_stop_reason_text_u8542("error"), "エラー")

    def test_all_four_are_distinct(self):
        values = {neo_stop_reason_text_u8542(r) for r in ("end", "length", "stop", "error")}
        self.assertEqual(len(values), 4)

    def test_returns_str(self):
        self.assertIsInstance(neo_stop_reason_text_u8542("end"), str)

    def test_repeated_call_is_stable(self):
        self.assertEqual(neo_stop_reason_text_u8542("stop"), neo_stop_reason_text_u8542("stop"))

    def test_mapping_order_is_fixed(self):
        self.assertEqual(
            [neo_stop_reason_text_u8542(r) for r in ("end", "length", "stop", "error")],
            ["完了", "上限到達", "停止指示", "エラー"],
        )

    # 異常系: 未知の語と型違いを確認する

    def test_rejects_unknown_word(self):
        with self.assertRaises(ValueError):
            neo_stop_reason_text_u8542("timeout")

    def test_rejects_uppercase(self):
        with self.assertRaises(ValueError):
            neo_stop_reason_text_u8542("END")

    def test_rejects_empty_string(self):
        with self.assertRaises(ValueError):
            neo_stop_reason_text_u8542("")

    def test_rejects_whitespace_padded(self):
        with self.assertRaises(ValueError):
            neo_stop_reason_text_u8542(" end")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_stop_reason_text_u8542(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_stop_reason_text_u8542(0)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_stop_reason_text_u8542(b"end")

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_stop_reason_text_u8542(True)


if __name__ == "__main__":
    unittest.main()
