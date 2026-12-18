# neo_chat_export_name_text（U9083）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"書き出し名の正常系、形式エラー、型エラーを試験する"}}
import unittest

from neo_chat_export_name_text import neo_chat_export_name_text


class NeoChatExportNameTextTest(unittest.TestCase):
    # {"責務":{"NeoChatExportNameTextTest":"書き出し名の結果と拒否する入力を試験する"}}

    # 試験名: 名前と日付を「_」でつなぐ
    def test_joins_name_and_date(self):
        self.assertEqual(neo_chat_export_name_text("相談", "2026-12-18"), "相談_2026-12-18")

    # 試験名: 年月日の境界（うるう日と年末）を受け付ける
    def test_date_boundaries(self):
        self.assertEqual(neo_chat_export_name_text("a", "2028-02-29"), "a_2028-02-29")
        self.assertEqual(neo_chat_export_name_text("a", "2026-12-31"), "a_2026-12-31")

    # 試験名: 存在しない日付や形式違いは ValueError
    def test_bad_date_is_value_error(self):
        for bad in ("2026-02-30", "2026/12/18", "2026-1-1", "20261218", "2026-12-18\n"):
            with self.assertRaises(ValueError):
                neo_chat_export_name_text("相談", bad)

    # 試験名: 空または空白だけの名前は ValueError
    def test_empty_name_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_export_name_text("", "2026-12-18")
        with self.assertRaises(ValueError):
            neo_chat_export_name_text("  ", "2026-12-18")

    # 試験名: str 以外は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_export_name_text(None, "2026-12-18")
        with self.assertRaises(TypeError):
            neo_chat_export_name_text("相談", 20261218)


if __name__ == "__main__":
    unittest.main()
