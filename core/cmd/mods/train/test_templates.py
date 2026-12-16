# 書式のひな形（templates.py）の試験。差し込み・欠けた値の拒否・未知の名前の拒否・一覧の件数を確かめる。
# {"責務":{"module":"templates.py の render と list_names と一覧の整合を unittest で確かめる"},
#  "処理":["差し込みの結果を完全一致で比べる","欠けた値・未知の名前・辞書でない値を ValueError で拒否することを確かめる","一覧の件数と、各ひな形の差し込みの語が本文と一致することを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{}}
import unittest

import templates


# {"責務":{"TemplateTest":"ひな形の差し込み・拒否・一覧を試験する"},
#  "処理":["各試験は templates の公開の関数だけを呼ぶ"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{}}
class TemplateTest(unittest.TestCase):
    # 差し込みの結果が、本文の語を値に置き換えたものと一致することを確かめる
    def test_render_substitutes_values(self):
        out = templates.render("お礼状", {
            "宛名": "山田",
            "挨拶": "先日はありがとうございました。",
            "本文": "おかげさまで助かりました。",
            "結びの言葉": "今後ともよろしくお願いします。",
            "日付": "2026年12月14日",
            "差出人": "佐藤",
        })
        self.assertEqual(
            out,
            "山田 様\n\n先日はありがとうございました。\n\nおかげさまで助かりました。\n\n"
            "今後ともよろしくお願いします。\n\n2026年12月14日\n佐藤\n",
        )

    # 差し込んだ値の中の {語} の形は置き換えずに、そのまま残ることを確かめる
    def test_values_are_not_rescanned(self):
        out = templates.render("報告書", {
            "件名": "{提出者}",
            "提出先": "総務",
            "提出者": "田中",
            "概要": "概要",
            "結果": "結果",
        })
        self.assertIn("件名：{提出者}\n", out)

    # 差し込みの語が values に無い時は ValueError になることを確かめる
    def test_missing_value_is_rejected(self):
        with self.assertRaises(ValueError):
            templates.render("議事録", {"日付": "2026-12-14", "件名": "定例"})

    # 値が文字列でない時と、values が辞書でない時は ValueError になることを確かめる
    def test_non_string_value_and_non_dict_are_rejected(self):
        values = {"日付": "a", "件名": "b", "出席者": "c", "決定事項": "d", "次回予定": 5}
        with self.assertRaises(ValueError):
            templates.render("議事録", values)
        with self.assertRaises(ValueError):
            templates.render("議事録", ["日付"])

    # 未知の名前は ValueError になることを確かめる
    def test_unknown_name_is_rejected(self):
        with self.assertRaises(ValueError):
            templates.render("存在しない", {})
        with self.assertRaises(ValueError):
            templates.render(None, {})

    # 一覧の件数が九つで、既存の三件と U4101〜U4106 の六件の名前が揃っていることを確かめる
    def test_list_names_count_and_content(self):
        names = templates.list_names()
        self.assertEqual(len(names), 9)
        self.assertEqual(set(names), {
            "議事録", "報告書", "お礼状",
            "保護者への連絡", "案内文", "依頼状", "思い出の文", "手紙", "報告の文",
        })

    # 各ひな形の差し込みの語が、本文の {語} と一致することを確かめる
    def test_declared_slots_match_body(self):
        for name in templates.list_names():
            body = templates.TEMPLATES[name]["body"]
            found = set(templates._SLOT_RE.findall(body))
            self.assertEqual(found, set(templates.TEMPLATES[name]["slots"]), name)


if __name__ == "__main__":
    unittest.main()
