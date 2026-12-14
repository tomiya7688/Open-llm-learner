#!/usr/bin/env python3
# 知識と言葉の部品の試験: 音数の数え方、句の判定、表の照合、旧字体の変換、人名の揺れ、筆順、数式の検査、条例の検索、音階と不正入力の拒否を確かめる。
# {"責務":{"WordToolsTest":"知識と言葉の部品が規則と表どおりに動き、不正な入力を拒否することを確かめる"},
#  "処理":["音数の数え方と句の判定を確かめる","表の照合・変換・揺れ・筆順を確かめる","数式の検査・条例の検索・音階を確かめる","不正な入力が ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import word_tools  # noqa: E402


# {"責務":{"WordToolsTest":"知識と言葉の部品の試験"},"処理":["音数・句・表・変換・揺れ・筆順・数式・条例・音階の順に確かめる"],"引数":[],"戻り値":[],"副作用":{}}
class WordToolsTest(unittest.TestCase):

    def test_mora_counts_youon_and_sokuon_as_one(self):
        # {"責務":{"test_mora_counts_youon_and_sokuon_as_one":"拗音・促音・撥音・長音を一つに数えることを確かめる"},"処理":["拗音と促音を含む読みの音数を確かめる","長音と撥音を含む読みの音数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(word_tools.count_mora("こうえん")["count"], 4)
        self.assertEqual(word_tools.count_mora("きょう")["count"], 2)
        self.assertEqual(word_tools.count_mora("がっこう")["count"], 4)
        self.assertEqual(word_tools.count_mora("ちょっと")["count"], 3)
        self.assertEqual(word_tools.count_mora("しゅうかん")["count"], 4)
        self.assertEqual(word_tools.count_mora("ファイル")["count"], 3)
        self.assertEqual(word_tools.count_mora("ーん")["count"], 2)

    def test_mora_ignores_spaces_and_normalizes_dakuten(self):
        # {"責務":{"test_mora_ignores_spaces_and_normalizes_dakuten":"空白を数えず、結合の濁点を一字として数えることを確かめる"},"処理":["空白を含む読みを確かめる","結合の濁点（U+3099）を含む読みを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(word_tools.count_mora("か げ ろ う")["count"], 4)
        self.assertEqual(word_tools.count_mora("が")["count"], 1)
        result = word_tools.count_mora("きょう")
        self.assertEqual(result["display"], "2音")
        self.assertEqual(result["breakdown"][1]["count"], 0)

    def test_haiku_judgement(self):
        # {"責務":{"test_haiku_judgement":"句の音数が型どおりかの判定と、型と違う時の表示を確かめる"},"処理":["5・7・5の句を型どおりと判定する","字余りの句を型と違うと判定する"],"引数":[],"戻り値":[],"副作用":{}}
        result = word_tools.check_haiku(["ふるいけや", "かわずとびこむ", "みずのおと"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["counts"], [5, 7, 5])
        self.assertIn("型どおり", result["display"])
        result = word_tools.check_haiku(["ふるいけや", "かわずとびこむみず", "みずのおと"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["counts"], [5, 9, 5])

    def test_place_reading_ignores_spaces_and_separators(self):
        # {"責務":{"test_place_reading_ignores_spaces_and_separators":"地名の照合で空白と区切り記号の差を無視することを確かめる"},"処理":["表の地名に空白があっても一致することを確かめる","表にない地名は見つからないと返すことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        table = {"大阪府 堺市": "さかいし", "東京都・港区": "みなとく"}
        result = word_tools.find_place_reading("大阪府堺市", table)
        self.assertTrue(result["found"])
        self.assertEqual(result["display"], "大阪府堺市の読み: さかいし")
        self.assertTrue(word_tools.find_place_reading("東京都港区", table)["found"])
        self.assertFalse(word_tools.find_place_reading("京都市", table)["found"])

    def test_pronunciation_and_material_standard_lookup(self):
        # {"責務":{"test_pronunciation_and_material_standard_lookup":"発音と規格の表の照合を確かめる"},"処理":["発音の一覧を照合する","規格の番号の空白の差を無視して照合する"],"引数":[],"戻り値":[],"副作用":{}}
        pronunciation = {"橋": "はし（高低）"}
        self.assertIn("はし", word_tools.find_pronunciation("橋", pronunciation)["display"])
        standards = {"JIS G 3101": "一般構造用圧延鋼材"}
        self.assertTrue(word_tools.find_material_standard("jisg3101", standards)["found"])

    def test_convert_variants_prefers_longest_key(self):
        # {"責務":{"test_convert_variants_prefers_longest_key":"旧字体の変換で長い見出しを優先し、表にない字を残すことを確かめる"},"処理":["一字の見出しを変換する","長い見出しが一字の見出しより優先されることを確かめる","表にない字がそのまま残ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        result = word_tools.convert_variants("國學院", {"國": "国", "學": "学"})
        self.assertEqual(result["display"], "国学院")
        self.assertEqual(len(result["breakdown"]), 2)
        result = word_tools.convert_variants("廣島県", {"廣島": "広島", "廣": "広"})
        self.assertEqual(result["display"], "広島県")
        self.assertEqual(result["breakdown"][0]["index"], 0)

    def test_canonical_name_unifies_spelling(self):
        # {"責務":{"test_canonical_name_unifies_spelling":"人名の綴りの揺れが正式な表記に寄ることを確かめる"},"処理":["大文字小文字と中黒の違いを無視して一致させる","表にない綴りは見つからないと返す"],"引数":[],"戻り値":[],"副作用":{}}
        table = {"Jon Smith": ["Jon Smyth", "John Smith"]}
        result = word_tools.canonical_name("john-smith", table)
        self.assertTrue(result["found"])
        self.assertEqual(result["canonical"], "Jon Smith")
        self.assertFalse(word_tools.canonical_name("Anna", table)["found"])

    def test_canonical_name_rejects_conflicting_spelling(self):
        # {"責務":{"test_canonical_name_rejects_conflicting_spelling":"同じ綴りが二つの正式な表記に属する表を拒否することを確かめる"},"処理":["同じ綴りを二つの正式な表記に割り当てた表を渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            word_tools.canonical_name("A", {"A": ["X"], "B": ["X"]})

    def test_stroke_order_lists_strokes_in_order(self):
        # {"責務":{"test_stroke_order_lists_strokes_in_order":"筆順が画の順に並ぶことを確かめる"},"処理":["表の画の一覧から表示を作る","表にない字は found が False になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        table = {"永": ["側", "横", "縦"]}
        result = word_tools.stroke_order("永", table)
        self.assertEqual(result["display"], "1画目 側 2画目 横 3画目 縦")
        self.assertFalse(word_tools.stroke_order("川", table)["found"])

    def test_latex_accepts_valid_and_returns_unchanged(self):
        # {"責務":{"test_latex_accepts_valid_and_returns_unchanged":"正しい数式がそのまま返ることを確かめる"},"処理":["分数・\\left\\right・環境・エスケープした波かっこを検査する"],"引数":[],"戻り値":[],"副作用":{}}
        for formula in [r"\frac{a}{b}", r"\left( x \right)", r"\{x\}", r"\{x", r"\begin{pmatrix} 1 \end{pmatrix}", r"a \\ b"]:
            self.assertEqual(word_tools.check_latex(formula), formula)

    def test_latex_rejects_broken_formula(self):
        # {"責務":{"test_latex_rejects_broken_formula":"壊れた数式を ValueError で拒否することを確かめる"},"処理":["波かっこ・\\left\\right・環境の不一致を拒否する","\\ の後の記号がない時と制御文字を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        for formula in [r"\frac{a}{b", r"\left( x", r"\right)", r"\begin{a}\end{b}", "\\", "a\x01", "x}", r"\begin{a}"]:
            with self.assertRaises(ValueError, msg=formula):
                word_tools.check_latex(formula)

    def test_search_ordinances_requires_all_terms(self):
        # {"責務":{"test_search_ordinances_requires_all_terms":"条例の検索が全ての語を含む条例だけを返すことを確かめる"},"処理":["両方の語を含む条例を見つける","一方しか含まない条例を除く","全角の英字と大文字小文字の差を無視する"],"引数":[],"戻り値":[],"副作用":{}}
        records = [
            {"title": "防災条例", "body": "避難所にはAEDを設置する。届出は市長に行う。"},
            {"title": "道路条例", "body": "道路の届出を行う。"},
        ]
        found = word_tools.search_ordinances("ＡＥＤ 届出", records)
        self.assertEqual([item["title"] for item in found], ["防災条例"])
        self.assertEqual(word_tools.search_ordinances("aed", records)[0]["title"], "防災条例")
        self.assertEqual(word_tools.search_ordinances("届出", records)[1]["title"], "道路条例")

    def test_scale_notes_major_and_flat_key(self):
        # {"責務":{"test_scale_notes_major_and_flat_key":"長音階の音名と、フラットの主音の綴りを確かめる"},"処理":["C の長音階を確かめる","B♭ の長音階を嬰記号の表記で確かめる","短音階の主音 A を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(word_tools.scale_notes("C", word_tools.MAJOR_STEPS)["display"], "C D E F G A B C")
        self.assertEqual(word_tools.scale_notes("Bb", word_tools.MAJOR_STEPS)["display"], "A# C D D# F G A A#")
        self.assertEqual(word_tools.scale_notes("A", word_tools.MINOR_STEPS)["display"], "A B C D E F G A")

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な入力を ValueError で拒否することを確かめる"},"処理":["読みに仮名以外・空・先頭の小書きを渡す","句の数と型の数の違い、表の型違い、主音や音程の不正を渡す","一字の指定が二字の時を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        for reading in ["春", "", "ゃ", 5]:
            with self.assertRaises(ValueError, msg=repr(reading)):
                word_tools.count_mora(reading)
        with self.assertRaises(ValueError):
            word_tools.check_haiku(["ふるいけや", "かわずとびこむ"])
        with self.assertRaises(ValueError):
            word_tools.check_haiku(["ふるいけや"], pattern=(True,))
        with self.assertRaises(ValueError):
            word_tools.find_place_reading("大阪", ["not", "a", "table"])
        with self.assertRaises(ValueError):
            word_tools.stroke_order("永永", {"永": ["側"]})
        with self.assertRaises(ValueError):
            word_tools.scale_notes("H", word_tools.MAJOR_STEPS)
        with self.assertRaises(ValueError):
            word_tools.scale_notes("C", (2, 2, 1))


if __name__ == "__main__":
    unittest.main()
