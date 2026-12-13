#!/usr/bin/env python3
# サブエージェントの呼び出し割合の検査（model_mix.py）の試験（U970）。
# {"責務":{"ModelMixTest":"割合の計算・合計 0・目安の内外・不明の数え方・引数の既定を、git に頼らず一覧で確かめる"},
#  "処理":["コミット本文の一覧を直接作って関数に渡す","戻り値と判定を確かめる"],
#  "引数":[],"戻り値":[],"副作用":"なし"}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_mix as m  # noqa: E402


def msg(model):
    # 指定したモデルの Implemented-By 付きコミット本文を作る。
    return f"実装\n\nImplemented-By: subagent model={model}\n"


class ModelMixTest(unittest.TestCase):
    # {"責務":{"ModelMixTest":"model_mix の関数を一覧だけで試験する"}}

    def test_ratio_divides_by_total(self):
        # {"責務":{"test_ratio_divides_by_total":"件数を合計で割った割合になることを確かめる"}}
        self.assertAlmostEqual(m.ratio(1, 4), 0.25)
        self.assertAlmostEqual(m.ratio(3, 4), 0.75)

    def test_ratio_zero_total_is_zero(self):
        # {"責務":{"test_ratio_zero_total_is_zero":"合計 0 の時に割り算をせず 0.0 になることを確かめる"}}
        self.assertEqual(m.ratio(0, 0), 0.0)

    def test_tally_counts_each_name_and_total(self):
        # {"責務":{"test_tally_counts_each_name_and_total":"名前ごとの件数と合計が正しいことを確かめる"}}
        counts = m.tally(["haiku", "haiku", "sonnet", "不明"])
        self.assertEqual(counts["haiku"], 2)
        self.assertEqual(counts["sonnet"], 1)
        self.assertEqual(counts["opus"], 0)
        self.assertEqual(counts["不明"], 1)
        self.assertEqual(counts["合計"], 4)

    def test_collect_skips_commits_without_trailer(self):
        # {"責務":{"test_collect_skips_commits_without_trailer":"Implemented-By の無いコミットを数えないことを確かめる"}}
        messages = ["ルールだけ", msg("haiku"), "作業表だけ", msg("sonnet")]
        self.assertEqual(m.collect_models(messages, 10), ["haiku", "sonnet"])

    def test_collect_stops_at_last(self):
        # {"責務":{"test_collect_stops_at_last":"last 件に達したら、それより古いコミットを数えないことを確かめる"}}
        messages = [msg("haiku"), msg("haiku"), msg("sonnet")]
        self.assertEqual(m.collect_models(messages, 2), ["haiku", "haiku"])

    def test_unknown_names_are_counted_as_unknown(self):
        # {"責務":{"test_unknown_names_are_counted_as_unknown":"許可外の名前と model= の無い記録が不明になることを確かめる"}}
        self.assertEqual(m.model_of("Implemented-By: subagent model=gpt-x\n"), "不明")
        self.assertEqual(m.model_of("Implemented-By: human\n"), "不明")
        self.assertIsNone(m.model_of("記録なし\n"))

    def test_zero_total_prints_no_record_and_exits_zero(self):
        # {"責務":{"test_zero_total_prints_no_record_and_exits_zero":"合計 0 の時は「記録なし」だけで、判定が OK になることを確かめる"}}
        lines, over = m.report_lines(m.tally([]), 0.25, 0.0)
        self.assertEqual(lines, ["記録なし"])
        self.assertFalse(over)

    def test_within_target_exits_zero_with_default_line(self):
        # {"責務":{"test_within_target_exits_zero_with_default_line":"sonnet が目安の内なら超過にならず、既定の行が最後に出ることを確かめる"}}
        counts = m.tally(["haiku"] * 3 + ["sonnet"])
        lines, over = m.report_lines(counts, 0.25, 0.0)
        self.assertFalse(over)
        self.assertEqual(lines[-1], "次の委任の既定: haiku")

    def test_sonnet_over_target_is_over_with_advice(self):
        # {"責務":{"test_sonnet_over_target_is_over_with_advice":"sonnet が目安を超えたら超過になり、判断の印の助言が出ることを確かめる"}}
        counts = m.tally(["haiku"] + ["sonnet"] * 3)
        lines, over = m.report_lines(counts, 0.25, 0.0)
        self.assertTrue(over)
        self.assertIn("次の委任は haiku。sonnet は作業表の行に判断の印がある時だけ", lines)
        self.assertEqual(lines[-1], "次の委任の既定: haiku（判断が要る行だけ sonnet）")

    def test_opus_over_target_is_over(self):
        # {"責務":{"test_opus_over_target_is_over":"opus が目安を超えたら sonnet が少なくても超過になることを確かめる"}}
        counts = m.tally(["haiku"] * 9 + ["opus"])
        self.assertTrue(m.is_over(counts, 0.25, 0.0))

    def test_exactly_at_target_is_not_over(self):
        # {"責務":{"test_exactly_at_target_is_not_over":"割合がちょうど目安の時は超過にしないことを確かめる"}}
        counts = m.tally(["haiku"] * 3 + ["sonnet"])
        self.assertFalse(m.is_over(counts, 0.25, 0.0))

    def test_default_arguments(self):
        # {"責務":{"test_default_arguments":"引数を省いた時の既定値（40・0.25・0.0）を確かめる"}}
        args = m.parse_args([])
        self.assertEqual(args.last, 40)
        self.assertEqual(args.target_sonnet, 0.25)
        self.assertEqual(args.target_opus, 0.0)


if __name__ == "__main__":
    unittest.main()
