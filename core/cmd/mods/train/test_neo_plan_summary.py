# neo_plan_summary の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"段階数と層の文字数の要約、stages・layers の欠落と型の拒否を試験する"}}
import unittest

from neo_plan_summary import summarize_plan


class SummarizePlanTest(unittest.TestCase):
    # {"責務":{"SummarizePlanTest":"summarize_plan の正常系と拒否系を試験する"}}

    # 試験名: 段階数と層の文字数が dict になる
    def test_counts_stages_and_layer_chars(self):
        plan = {"stages": ["a", "b", "c"], "layers": "attn,mlp"}
        self.assertEqual(summarize_plan(plan), {"stage_count": 3, "layer_count": 8})

    # 試験名: 段階が空のリストと、層が空の文字列は 0 として数える
    def test_empty_stages_and_layers_count_zero(self):
        self.assertEqual(
            summarize_plan({"stages": [], "layers": ""}),
            {"stage_count": 0, "layer_count": 0},
        )

    # 試験名: stages が無い、またはリストでないと ValueError になる
    def test_missing_or_non_list_stages_raise_value_error(self):
        with self.assertRaises(ValueError):
            summarize_plan({"layers": "a"})
        with self.assertRaises(ValueError):
            summarize_plan({"stages": "abc", "layers": "a"})

    # 試験名: layers が無いと ValueError、文字列でないと TypeError になる
    def test_layers_missing_or_wrong_type(self):
        with self.assertRaises(ValueError):
            summarize_plan({"stages": []})
        with self.assertRaises(TypeError):
            summarize_plan({"stages": [], "layers": 3})

    # 試験名: plan が dict でないと TypeError になる
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_plan(["stages"])


if __name__ == "__main__":
    unittest.main()
