# neo_card_title の試験。正常系と拒否系を unittest で確かめる。
import unittest

from neo_card_title import card_title


class CardTitleTest(unittest.TestCase):
    # 正常系: 見出しの形と前後の空白の扱い

    def test_builds_title(self):
        # 『Tomiya モデル 名前 v1.2.3』の形になること
        self.assertEqual(card_title("名前", "1.2.3"), "Tomiya モデル 名前 v1.2.3")

    def test_strips_surrounding_spaces(self):
        # 前後の空白は除いてから組み立てること
        self.assertEqual(card_title("  名前 ", " 1.2.3 "), "Tomiya モデル 名前 v1.2.3")

    # 拒否系: 空・空白のみ・型違いを拒否すること

    def test_rejects_blank_model(self):
        # 空白のみのモデル名は ValueError
        with self.assertRaises(ValueError):
            card_title("   ", "1.2.3")

    def test_rejects_empty_version(self):
        # 空のバージョンは ValueError
        with self.assertRaises(ValueError):
            card_title("名前", "")

    def test_rejects_non_string(self):
        # 非 str の model は TypeError
        with self.assertRaises(TypeError):
            card_title(None, "1.2.3")


if __name__ == "__main__":
    unittest.main()
