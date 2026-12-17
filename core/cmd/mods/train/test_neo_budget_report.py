# neo_budget_report の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_budget_report import report_lines
from neo_plan_pipeline import run_plan


# 試験用の計画を作る。成り立つ計画は層が 3 つで、枠は 2。
def _ok_plan():
    return run_plan(
        {"tier": "gpu_low", "layers": "M W G"},
        [100, 50, 80],
        120,
        60,
        [0, 1, 2],
        2,
        [(9, 0, 10, 0)],
        30,
    )


# {"責務":{"ReportLinesTest":"report_lines の表示行、問題の説明、空の入力、不正な入力を確かめる"},
#  "処理":["成り立つ計画で、配置と歩数の行が出ることを確かめる","問題のある計画で、符号は説明文、知らない文は「問題:」の行になることを確かめる","空の配置と歩数 0 の計画を確かめる","不正な型や欠けたキーが例外になることを確かめる"]}
class ReportLinesTest(unittest.TestCase):
    # 正常: 成り立つ計画は、階層・並び・配置・歩数の 4 行になる
    def test_ok_plan_gives_four_lines(self):
        lines = report_lines(_ok_plan())
        self.assertEqual(
            lines,
            [
                "資源の階層: gpu_low",
                "層の並び: M W G",
                "配置: VRAM 1 層、RAM 1 層、ストレージ 1 層",
                "歩数の見積もり: 120",
            ],
        )

    # 正常: 符号の問題は、説明文に置き換わる
    def test_known_code_is_explained(self):
        plan = {
            "config": {"tier": "cpu_only", "layers": ""},
            "ok": False,
            "problems": ["composition_empty"],
            "placement": None,
            "budget": None,
        }
        lines = report_lines(plan)
        self.assertEqual(lines[2], "層の並びが空です。")
        self.assertEqual(len(lines), 3)

    # 問題: 符号でない問題文は「問題: 元の文」として示す
    def test_unknown_problem_text_is_kept(self):
        result = run_plan({"tier": "gpu_low", "layers": "M X G"}, [1, 1, 1], 10, 10, [0, 1, 2], 1, [], 30)
        lines = report_lines(result)
        self.assertFalse(result["ok"])
        self.assertTrue(all(line.startswith("問題: ") for line in lines[2:]))
        self.assertEqual(len(lines), 2 + len(result["problems"]))

    # 空: 問題が 0 件で ok が False なら、先頭の 2 行だけになる
    def test_no_problems_gives_header_only(self):
        plan = {"config": {"tier": "cpu_only", "layers": "G"}, "ok": False, "problems": [], "placement": None, "budget": None}
        self.assertEqual(report_lines(plan), ["資源の階層: cpu_only", "層の並び: G"])

    # 空: RAM とストレージに層が無い時は、その数が 0 と表示される
    def test_empty_ram_and_storage_show_zero(self):
        result = run_plan({"tier": "cpu_only", "layers": "G"}, [10], 100, 0, [], 1, [], 30)
        lines = report_lines(result)
        self.assertEqual(lines[2], "配置: VRAM 1 層、RAM 0 層、ストレージ 0 層")
        self.assertEqual(lines[3], "歩数の見積もり: 0")

    # 不正: plan が辞書でなければ TypeError
    def test_plan_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            report_lines([])

    # 不正: 必須キーが欠けていれば ValueError
    def test_missing_key_raises_value_error(self):
        plan = _ok_plan()
        del plan["budget"]
        with self.assertRaises(ValueError):
            report_lines(plan)

    # 不正: ok が bool でなければ TypeError
    def test_ok_not_bool_raises_type_error(self):
        plan = _ok_plan()
        plan["ok"] = 1
        with self.assertRaises(TypeError):
            report_lines(plan)

    # 不正: problems が配列でなければ TypeError
    def test_problems_not_list_raises_type_error(self):
        plan = {"config": {"tier": "cpu_only", "layers": "G"}, "ok": False, "problems": "x", "placement": None, "budget": None}
        with self.assertRaises(TypeError):
            report_lines(plan)

    # 不正: 問題の要素が文字列でなければ TypeError
    def test_problem_not_str_raises_type_error(self):
        plan = {"config": {"tier": "cpu_only", "layers": "G"}, "ok": False, "problems": [3], "placement": None, "budget": None}
        with self.assertRaises(TypeError):
            report_lines(plan)

    # 不正: config が辞書でなければ TypeError
    def test_config_not_dict_raises_type_error(self):
        plan = _ok_plan()
        plan["config"] = "gpu_low"
        with self.assertRaises(TypeError):
            report_lines(plan)

    # 不正: 成り立つ計画で配置の値が配列でなければ TypeError
    def test_placement_value_not_list_raises_type_error(self):
        plan = _ok_plan()
        plan["placement"]["vram"] = 1
        with self.assertRaises(TypeError):
            report_lines(plan)


if __name__ == "__main__":
    unittest.main()
