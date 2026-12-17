# neo_plan_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"配置計画の説明文、必須キーの欠落、型違い、空のリストを試験する"}}
import unittest

from neo_plan_text import plan_text


def _sample_plan():
    # 試験用の正常な配置計画を新しく作る
    return {
        "tier": "gpu_high",
        "layers": "MMMW MMMG MMMW MMMG",
        "vram": [0, 1, 2],
        "ram": [3],
        "storage": [4, 5],
    }


class PlanTextTest(unittest.TestCase):
    # {"責務":{"PlanTextTest":"plan_text の説明文と拒否する入力を試験する"}}

    # 試験名: 正常な計画が仕様の順に改行区切りの説明文になる
    def test_normal_plan_builds_lines_in_order(self):
        text = plan_text(_sample_plan())
        self.assertEqual(
            text.split("\n"),
            [
                "資源の階層: gpu_high",
                "層の並び: MMMW MMMG MMMW MMMG",
                "VRAM に置く層の数: 3",
                "RAM に置く層の数: 1",
                "ストレージに置く層の数: 2",
            ],
        )

    # 試験名: 空のリストは 0 層として説明される
    def test_empty_lists_count_as_zero(self):
        plan = _sample_plan()
        plan["vram"] = []
        plan["ram"] = []
        plan["storage"] = []
        text = plan_text(plan)
        self.assertIn("VRAM に置く層の数: 0", text)
        self.assertIn("RAM に置く層の数: 0", text)
        self.assertIn("ストレージに置く層の数: 0", text)

    # 試験名: 空の文字列の tier と layers もそのまま説明に入る
    def test_empty_strings_are_kept(self):
        plan = _sample_plan()
        plan["tier"] = ""
        plan["layers"] = ""
        text = plan_text(plan)
        self.assertTrue(text.startswith("資源の階層: \n層の並び: \n"))

    # 試験名: 必須キーが欠けると ValueError になる
    def test_missing_required_key_raises_value_error(self):
        for key in ["tier", "layers", "vram", "ram", "storage"]:
            with self.subTest(missing=key):
                plan = _sample_plan()
                del plan[key]
                with self.assertRaises(ValueError):
                    plan_text(plan)

    # 試験名: 文字列項目の型違いは TypeError になる
    def test_wrong_string_type_raises_type_error(self):
        for key in ["tier", "layers"]:
            with self.subTest(key=key):
                plan = _sample_plan()
                plan[key] = 1
                with self.assertRaises(TypeError):
                    plan_text(plan)

    # 試験名: リスト項目の型違いや整数でない要素は TypeError になる
    def test_wrong_list_type_raises_type_error(self):
        cases = [
            ("vram", "0,1"),
            ("ram", None),
            ("storage", [1.5]),
            ("vram", ["a"]),
            ("ram", [True]),
        ]
        for key, value in cases:
            with self.subTest(key=key, value=value):
                plan = _sample_plan()
                plan[key] = value
                with self.assertRaises(TypeError):
                    plan_text(plan)

    # 試験名: 負の層番号は ValueError になる
    def test_negative_item_raises_value_error(self):
        plan = _sample_plan()
        plan["storage"] = [-1]
        with self.assertRaises(ValueError):
            plan_text(plan)

    # 試験名: 辞書でない入力は TypeError になる
    def test_non_dict_raises_type_error(self):
        for bad in [None, [], "plan", 0]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    plan_text(bad)

    # 試験名: 入力の辞書は変更されない
    def test_input_is_not_modified(self):
        plan = _sample_plan()
        before = repr(plan)
        plan_text(plan)
        self.assertEqual(repr(plan), before)


if __name__ == "__main__":
    unittest.main()
