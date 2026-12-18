# neo_chat_export_name_text_u9239（U9239）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"書き出しの名前と日付の連結、形式・空・型違いの拒否を試験する"}}
import unittest

from neo_chat_export_name_text_u9239 import neo_chat_export_name_text_u9239


class NeoChatExportNameTextU9239Test(unittest.TestCase):
    # {"責務":{"NeoChatExportNameTextU9239Test":"名前_日付の作成結果と拒否する入力を試験する"}}

    # 試験名: 名前と日付を「名前_日付」にする
    def test_joins_name_and_date(self):
        self.assertEqual(neo_chat_export_name_text_u9239("chat", "2026-12-18"), "chat_2026-12-18")

    # 試験名: 日付の形式が違う時は ValueError
    def test_wrong_date_format_raises_value_error(self):
        for date in ("2026/12/18", "2026-1-8", "20261218", "2026-12-18 ", "2026-02-30"):
            with self.subTest(date=date):
                with self.assertRaises(ValueError):
                    neo_chat_export_name_text_u9239("chat", date)

    # 試験名: 名前が空（空白だけを含む）時は ValueError
    def test_empty_name_raises_value_error(self):
        for name in ("", "   "):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    neo_chat_export_name_text_u9239(name, "2026-12-18")

    # 試験名: 名前と日付が文字列でない時は TypeError
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_export_name_text_u9239(None, "2026-12-18")
        with self.assertRaises(TypeError):
            neo_chat_export_name_text_u9239("chat", 20261218)


if __name__ == "__main__":
    unittest.main()
