# 利用者の補助機能（第十四陣）の書式のひな形の試験（U4101〜U4106、U4118、U4121）。
# 新しい六件が全部の語で本文になること、語の欠けと値の型の誤りを ValueError で拒否すること、長い値で例外が出ないことを確かめる。
# {"責務":{"module":"templates.py の第十四陣の六件（保護者への連絡・案内文・依頼状・思い出の文・手紙・報告の文）を render で試験する"},
#  "処理":["六件それぞれで、全部の語を埋めると本文が出ることを確かめる","語が一つ欠けると ValueError になることを確かめる","値が文字列でないと ValueError になることを確かめる","10000 字の値で例外が出ないことを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{}}
import unittest

import templates


# 第十四陣の六件の名前と、各件の全部の語の値（試験用の固定の文字列）
# {"責務":{"R14_VALUES":"六件の名前から、その件の全部の語と値の辞書への対応を持つ"},
#  "処理":["各件の語は templates.TEMPLATES の slots と同じ並びにする"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{}}
R14_VALUES = {
    "保護者への連絡": {
        "宛名": "山田", "日付": "2026年12月14日", "児童名": "太郎",
        "連絡内容": "明日は持ち物の確認をお願いします。", "連絡先": "03-0000-0000", "差出人": "佐藤",
    },
    "案内文": {
        "宛名": "会員各位", "件名": "新年会", "日時": "2027年1月10日 18時", "場所": "公民館",
        "内容": "軽食を用意します。", "問い合わせ先": "事務局", "差出人": "鈴木",
    },
    "依頼状": {
        "宛名": "田中", "件名": "資料の提出", "依頼の内容": "過去三年分の資料をお送りください。",
        "期限": "2026年12月25日", "差出人": "高橋",
    },
    "思い出の文": {
        "題名": "夏の海", "日付": "2025年8月", "場面": "浜辺で花火を見た夜のこと。", "感じたこと": "忘れられない時間でした。",
    },
    "手紙": {
        "宛名": "伊藤", "季節の挨拶": "寒さが厳しくなりました。", "本文": "お元気でお過ごしでしょうか。",
        "結びの言葉": "ご自愛ください。", "差出人": "渡辺",
    },
    "報告の文": {
        "件名": "月次の進捗", "報告者": "中村", "日付": "2026年12月14日", "要点": "作業は予定どおり進んでいます。",
    },
}


# {"責務":{"R14Test":"第十四陣の六件の差し込み・語の欠け・値の型・長い値の境界を試験する"},
#  "処理":["各試験は templates の render と TEMPLATES だけを使う"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{}}
class R14Test(unittest.TestCase):
    # 六件それぞれで、全部の語を埋めると本文が出て、語の値が本文に入ることを確かめる
    def test_each_new_template_renders_with_all_slots(self):
        for name, values in R14_VALUES.items():
            with self.subTest(name=name):
                out = templates.render(name, values)
                self.assertIsInstance(out, str)
                self.assertTrue(out)
                for slot, value in values.items():
                    self.assertIn(value, out)
                # 差し込んだ後に残る {語} の形が無いことを確かめる
                self.assertEqual(templates._SLOT_RE.findall(out), [])

    # 六件それぞれで、語が一つ欠けると ValueError になることを確かめる
    def test_each_new_template_rejects_missing_slot(self):
        for name, values in R14_VALUES.items():
            for slot in list(values):
                with self.subTest(name=name, slot=slot):
                    partial = dict(values)
                    del partial[slot]
                    with self.assertRaises(ValueError):
                        templates.render(name, partial)

    # 六件それぞれで、値が文字列でないと ValueError になることを確かめる
    def test_each_new_template_rejects_non_string_value(self):
        for name, values in R14_VALUES.items():
            with self.subTest(name=name):
                bad = dict(values)
                first = next(iter(bad))
                bad[first] = 1
                with self.assertRaises(ValueError):
                    templates.render(name, bad)

    # 1万字（10000 字）の値を入れても、六件とも例外が出ずに本文が出ることを確かめる
    def test_long_value_of_10000_chars_does_not_raise(self):
        long_value = "あ" * 10000
        for name, values in R14_VALUES.items():
            with self.subTest(name=name):
                big = {slot: long_value for slot in values}
                out = templates.render(name, big)
                self.assertEqual(out.count(long_value), len(values))


if __name__ == "__main__":
    unittest.main()
