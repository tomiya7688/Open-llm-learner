"""wire_preset_recommend の配信 op の試験です。"""

import unittest

from wire_preset_recommend import OP_NAME, run


class WirePresetRecommendTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_preset_recommend_op")

    def test_basic_result(self):
        # 区分と目的から既定のプリセット名を返すか確かめる
        self.assertEqual(run({"tier": "gaming", "goal": "chat"}), {"preset": "small_transformer"})

    def test_classify_adds_suffix(self):
        # 分類の目的では _classifier 付きの名前を返すか確かめる
        self.assertEqual(
            run({"tier": "workstation", "goal": "classify"}),
            {"preset": "transformer_classifier"},
        )

    def test_extra_keys_are_ignored(self):
        # 必須以外のキーは結果に影響しないか確かめる
        self.assertEqual(
            run({"tier": "cpu_only", "goal": "translate", "note": "x"}),
            {"preset": "ngram"},
        )

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("tier", "gaming"), ("goal", "chat")])

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"goal": "chat"})
        with self.assertRaises(ValueError):
            run({"tier": "gaming"})
        with self.assertRaises(ValueError):
            run({})

    def test_non_str_value_raises_type_error(self):
        # 値が str でなければ recommend_preset の TypeError をそのまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"tier": 1, "goal": "chat"})

    def test_unknown_tier_raises_value_error(self):
        # 未知の区分は ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"tier": "unknown", "goal": "chat"})

    def test_unknown_goal_raises_value_error(self):
        # 未知の目的は ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"tier": "gaming", "goal": "unknown"})


if __name__ == "__main__":
    unittest.main()
