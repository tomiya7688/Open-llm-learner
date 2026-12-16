#!/usr/bin/env python3
# 雛形の差し込みの既定値の試験（第十四陣・U4141）: template_defaults.render_with_defaults が、値・既定値・既定値も無い欠損を設計どおりに扱うことを確かめる。
# {"責務":{"TemplateDefaultsR14Test":"template_defaults の render_with_defaults が、設計の全項目どおりに動くことを確かめる"},
#  "処理":["正しい例で本文が完成することを確かめる","値が無い語に既定値が使われ、値は既定値より優先することを確かめる","既定値も無い欠損と未知の名前を ValueError で拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import template_defaults  # noqa: E402
import templates  # noqa: E402


class TemplateDefaultsR14Test(unittest.TestCase):
    # {"責務":{"TemplateDefaultsR14Test":"雛形の差し込みの既定値の試験"},"処理":["U4141 の各項目を個別に確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    # 全ての語に値を渡すと、templates.render と同じ本文になることを確かめる
    def test_all_values_given_matches_render(self):
        values = {slot: "値" + slot for slot in templates.TEMPLATES["お礼状"]["slots"]}
        out = template_defaults.render_with_defaults("お礼状", values, {})
        self.assertEqual(out, templates.render("お礼状", values))

    # 値の無い語に既定値が使われることを確かめる
    def test_missing_value_uses_default(self):
        values = {"宛名": "田中", "挨拶": "拝啓", "本文": "本文", "結びの言葉": "敬具", "日付": "今日"}
        defaults = {"差出人": "事務局"}
        out = template_defaults.render_with_defaults("お礼状", values, defaults)
        self.assertIn("事務局", out)
        self.assertEqual(out, templates.render("お礼状", dict(values, 差出人="事務局")))

    # 値と既定値が両方ある語は、値が優先されることを確かめる
    def test_value_overrides_default(self):
        values = {"宛名": "田中", "挨拶": "拝啓", "本文": "本文", "結びの言葉": "敬具", "日付": "今日", "差出人": "本人"}
        defaults = {"差出人": "事務局"}
        out = template_defaults.render_with_defaults("お礼状", values, defaults)
        self.assertIn("本人", out)
        self.assertNotIn("事務局", out)

    # 既定値の辞書に無く、値も無い語は ValueError になることを確かめる
    def test_missing_without_default_raises(self):
        values = {"宛名": "田中", "挨拶": "拝啓", "本文": "本文", "結びの言葉": "敬具", "日付": "今日"}
        with self.assertRaises(ValueError):
            template_defaults.render_with_defaults("お礼状", values, {})

    # 既定値が文字列でない時は、差し込みで ValueError になることを確かめる
    def test_non_string_default_raises(self):
        values = {"宛名": "田中", "挨拶": "拝啓", "本文": "本文", "結びの言葉": "敬具", "日付": "今日"}
        with self.assertRaises(ValueError):
            template_defaults.render_with_defaults("お礼状", values, {"差出人": 3})

    # 未知のひな形の名前は ValueError になることを確かめる
    def test_unknown_name_raises(self):
        with self.assertRaises(ValueError):
            template_defaults.render_with_defaults("存在しない", {}, {})

    # values や defaults が辞書でない時は ValueError になることを確かめる
    def test_non_dict_arguments_raise(self):
        with self.assertRaises(ValueError):
            template_defaults.render_with_defaults("お礼状", [], {})
        with self.assertRaises(ValueError):
            template_defaults.render_with_defaults("お礼状", {}, None)


if __name__ == "__main__":
    unittest.main()
