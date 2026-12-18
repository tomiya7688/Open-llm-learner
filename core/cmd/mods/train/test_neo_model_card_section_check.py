import unittest

from neo_model_card_section_check import neo_model_card_section_check


class ModelCardSectionCheckTest(unittest.TestCase):
    # 正常系: 必須の節が全部あれば ok、足りなければ不足を返す

    def test_all_required_sections_are_ok(self):
        self.assertEqual(
            neo_model_card_section_check(["評価", "制限", "学習データ", "用途"]),
            {"ok": True, "problems": []},
        )

    def test_extra_sections_are_allowed(self):
        self.assertEqual(
            neo_model_card_section_check(["用途", "学習データ", "制限", "評価", "付録"]),
            {"ok": True, "problems": []},
        )

    def test_missing_sections_are_listed_in_sorted_order(self):
        self.assertEqual(
            neo_model_card_section_check(["用途"]),
            {"ok": False, "problems": sorted(["学習データ", "制限", "評価"])},
        )

    # 範囲境界: 空の集まりは全部が不足になる

    def test_empty_list_reports_all_missing(self):
        self.assertEqual(
            neo_model_card_section_check([]),
            {"ok": False, "problems": sorted(["用途", "学習データ", "制限", "評価"])},
        )

    # 拒否系: 型違いを確かめる

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_model_card_section_check("用途")
        with self.assertRaises(TypeError):
            neo_model_card_section_check(["用途", None])


if __name__ == "__main__":
    unittest.main()
