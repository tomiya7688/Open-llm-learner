# 方言の変換（U2105）の試験。置換、対応表に無い語の保持、地域名の拒否、changes の位置、空文字を確かめる。
# {"責務":{"DialectTest":"dialect モジュールの変換・検査・対応表の性質を確かめる試験"},
#  "処理":["変換の往復と置換を確かめる","地域名と文字列の拒否を確かめる","changes の位置を確かめる","対応表の件数・重複・部分一致の無さを確かめる"],
#  "補足":["標準ライブラリの unittest だけを使う"]}

import unittest

import dialect


# {"責務":{"DialectTest":"dialect の公開関数と対応表の試験をまとめる"},
#  "処理":["関西・東北の置換を確かめる","対応表に無い語は保持されることを確かめる","不正な地域名と文字列を拒否することを確かめる","置換箇所の位置と空文字を確かめる","対応表の性質を確かめる"],
#  "補足":["試験は地域名・文字列以外の引数を扱わない"]}
class DialectTest(unittest.TestCase):

    # 関西の標準語から方言への置換を確かめる
    def test_to_dialect_kansai(self):
        r = dialect.to_dialect("ありがとう、本当に", "kansai")
        self.assertEqual(r["text"], "おおきに、ほんまに")
        self.assertEqual([c["from"] for c in r["changes"]], ["ありがとう", "本当"])

    # 関西の方言から標準語への置換を確かめる
    def test_to_standard_kansai(self):
        r = dialect.to_standard("おおきに、ほんまに", "kansai")
        self.assertEqual(r["text"], "ありがとう、本当に")
        self.assertEqual([c["to"] for c in r["changes"]], ["ありがとう", "本当"])

    # 東北の置換を、標準語から方言へ、方言から標準語へ確かめる
    def test_tohoku_both_ways(self):
        r = dialect.to_dialect("どうして頑張るのか", "tohoku")
        self.assertEqual(r["text"], "なじょしてけっぱるのか")
        r2 = dialect.to_standard("なじょしてけっぱるのか", "tohoku")
        self.assertEqual(r2["text"], "どうして頑張るのか")

    # 対応表に無い語は、そのまま残り、changes にも入らない
    def test_unknown_words_are_kept(self):
        text = "東京へ行く。明日は晴れる。"
        r = dialect.to_dialect(text, "kansai")
        self.assertEqual(r["text"], text)
        self.assertEqual(r["changes"], [])
        r2 = dialect.to_standard(text, "tohoku")
        self.assertEqual(r2["text"], text)
        self.assertEqual(r2["changes"], [])

    # 同じ語が複数あれば、すべて置き換え、changes の位置は入力文の元の位置を指す
    def test_changes_positions(self):
        text = "本当と本当"
        r = dialect.to_dialect(text, "kansai")
        self.assertEqual(r["text"], "ほんまとほんま")
        self.assertEqual([c["position"] for c in r["changes"]], [0, 3])
        self.assertEqual(r["changes"][0], {"from": "本当", "to": "ほんま", "position": 0})

    # 置換後の語は再度置き換えず、往復で元の文に戻る
    def test_round_trip(self):
        text = "ありがとう。だめだと思う。そうだね。"
        d = dialect.to_dialect(text, "kansai")
        self.assertEqual(dialect.to_standard(d["text"], "kansai")["text"], text)

    # 空文字は空文字と空の changes を返す
    def test_empty_string(self):
        self.assertEqual(dialect.to_dialect("", "kansai"), {"text": "", "changes": []})
        self.assertEqual(dialect.to_standard("", "tohoku"), {"text": "", "changes": []})

    # 対応表に無い地域名と、文字列でない地域名は ValueError にする
    def test_rejects_unknown_region(self):
        for bad in ["kanto", "", "Kansai", None, True, 1]:
            with self.subTest(region=bad):
                with self.assertRaises(ValueError):
                    dialect.to_dialect("本当", bad)
                with self.assertRaises(ValueError):
                    dialect.to_standard("ほんま", bad)

    # 文字列でない文は TypeError にする
    def test_rejects_non_string_text(self):
        with self.assertRaises(TypeError):
            dialect.to_dialect(None, "kansai")
        with self.assertRaises(TypeError):
            dialect.to_standard(123, "tohoku")

    # 対応表は件数の上限以内で、値は空でなく、方言の語は重複しない
    def test_table_limits(self):
        for name, table in [("kansai", dialect.KANSAI_TABLE), ("tohoku", dialect.TOHOKU_TABLE)]:
            with self.subTest(region=name):
                self.assertLessEqual(len(table), dialect.MAX_ENTRIES)
                for k, v in table.items():
                    self.assertTrue(k and v)
                self.assertEqual(len(set(table.values())), len(table))

    # 対応表の語は互いに部分一致しない（長い語が短い語に食われる曖昧さを避ける）
    def test_table_keys_do_not_overlap(self):
        for table in (dialect.KANSAI_TABLE, dialect.TOHOKU_TABLE):
            keys = list(table)
            for a in keys:
                for b in keys:
                    if a != b:
                        self.assertNotIn(a, b)


if __name__ == "__main__":
    unittest.main()
