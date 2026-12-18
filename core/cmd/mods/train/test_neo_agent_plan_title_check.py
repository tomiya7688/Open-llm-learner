import unittest

from neo_agent_plan_title_check import neo_agent_plan_title_check


class NeoAgentPlanTitleCheckTest(unittest.TestCase):
    # 正常系: 空白だけでなく 120 字以下の名前は ok になることを確認する

    def test_ok_for_normal_title(self):
        self.assertEqual(neo_agent_plan_title_check("計画A"), {"ok": True, "problems": []})

    # 境界: 120 字は ok、121 字は問題になることを確認する

    def test_length_boundary(self):
        self.assertTrue(neo_agent_plan_title_check("a" * 120)["ok"])
        self.assertEqual(
            neo_agent_plan_title_check("a" * 121),
            {"ok": False, "problems": ["計画の名前が120文字を超えている"]},
        )

    # 拒否系: 空・空白だけの名前は問題として返す

    def test_problem_for_blank_title(self):
        for title in ["", "   ", " \t "]:
            with self.subTest(title=title):
                self.assertEqual(
                    neo_agent_plan_title_check(title),
                    {"ok": False, "problems": ["計画の名前が空白だけ"]},
                )

    # 型エラー: str 以外は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_plan_title_check(None)
        with self.assertRaises(TypeError):
            neo_agent_plan_title_check(120)


if __name__ == "__main__":
    unittest.main()
