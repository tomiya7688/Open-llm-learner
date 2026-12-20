"""wire_resource_summary の配信 op の試験です。"""

import unittest

from wire_resource_summary import OP_NAME, run


class WireResourceSummaryTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_resource_summary_op")

    def test_no_problems(self):
        # 問題が無い時の要約文と結果の形を確かめる
        result = run({"tier": "gaming", "preset": "balanced", "contract_problems": []})
        self.assertEqual(
            result,
            {"summary": "区分は gaming、プリセットは balanced です。契約に問題はありません。"},
        )

    def test_with_problems_counts_them(self):
        # 問題がある時に件数を添えるか確かめる
        result = run({"tier": "low_ram", "preset": "eco", "contract_problems": ["a", "b"]})
        self.assertEqual(
            result,
            {"summary": "区分は low_ram、プリセットは eco です。契約の問題は 2 件あります。"},
        )

    def test_missing_key_raises_value_error(self):
        # 必須キーが無い時に ValueError で、不足したキー名を含むか確かめる
        with self.assertRaises(ValueError) as ctx:
            run({"tier": "cpu_only", "preset": "eco"})
        self.assertIn("contract_problems", str(ctx.exception))

    def test_all_keys_missing_raises_value_error(self):
        # 空の dict では ValueError になるか確かめる
        with self.assertRaises(ValueError):
            run({})

    def test_non_dict_raises_type_error(self):
        # dict 以外の入力では TypeError になるか確かめる
        for bad in (None, "tier", ["tier"], 3):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    def test_invalid_tier_propagates_value_error(self):
        # 受け付けない区分は summarize_resource_plan の ValueError がそのまま伝わるか確かめる
        with self.assertRaises(ValueError):
            run({"tier": "unknown", "preset": "eco", "contract_problems": []})


if __name__ == "__main__":
    unittest.main()
