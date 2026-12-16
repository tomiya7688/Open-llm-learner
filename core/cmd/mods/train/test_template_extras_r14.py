# 利用者の雛形の登録（U4124）、雛形の一括差し込み（U4128）、雛形の本文の文字数（U4130）の試験。
# 正しい例、不正な例、境界（空、欠損、重複）を確かめる。一時フォルダも外部通信も使わない。
# {"責務":{"test_template_extras_r14":"template_extras の三つの関数を正常系・不正系・境界で確かめる"},
#  "処理":["register_template は正しい登録、名前の重複、語の欠け、型の誤りを確かめる","render_rows は正しい件、欠損、行番号つきの誤り、空の件数を確かめる","body_length は改行を除いた文字数と不正な型を確かめる","元の templates.TEMPLATES が変わらないことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）","通信":"なし"}}
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import template_extras  # noqa: E402
import templates  # noqa: E402


class RegisterTemplateTest(unittest.TestCase):
    # 正しい登録は、新しい名前の項目を足した辞書を返す
    def test_register_adds_entry(self):
        registry = template_extras.register_template("一言", "{宛名} 様\n{本文}", ("宛名", "本文"))
        self.assertIn("一言", registry)
        self.assertEqual(registry["一言"]["body"], "{宛名} 様\n{本文}")
        self.assertEqual(registry["一言"]["slots"], ("宛名", "本文"))

    # 既存の一覧（templates.TEMPLATES）の項目は、そのまま残る
    def test_register_keeps_builtin_entries(self):
        registry = template_extras.register_template("一言", "{a}", ("a",))
        for name in templates.list_names():
            self.assertIn(name, registry)

    # 元の一覧は書き換えない（保存しない）
    def test_register_does_not_mutate_source(self):
        before = copy.deepcopy(templates.TEMPLATES)
        template_extras.register_template("一言", "{a}", ("a",))
        self.assertEqual(templates.TEMPLATES, before)
        self.assertNotIn("一言", templates.TEMPLATES)

    # 指定した複写元（base）にも、同じように足すだけで書き換えない
    def test_register_with_base(self):
        base = {"x": {"body": "{a}", "slots": ("a",)}}
        registry = template_extras.register_template("y", "{b}", ("b",), base=base)
        self.assertEqual(set(registry), {"x", "y"})
        self.assertEqual(set(base), {"x"})

    # 本文に語が無い（空の本文を含む）雛形も登録できる（境界）
    def test_register_empty_body_and_no_slots(self):
        registry = template_extras.register_template("空", "", ())
        self.assertEqual(registry["空"]["body"], "")
        self.assertEqual(registry["空"]["slots"], ())

    # 名前が既存と重複すれば ValueError（既存の項目の上書きもしない）
    def test_duplicate_name_raises(self):
        with self.assertRaises(ValueError):
            template_extras.register_template("議事録", "{a}", ("a",))
        base = {"x": {"body": "{a}", "slots": ("a",)}}
        with self.assertRaises(ValueError):
            template_extras.register_template("x", "{a}", ("a",), base=base)

    # 名前が空文字、または文字列でなければ ValueError（境界）
    def test_bad_name_raises(self):
        for bad in ("", None, 3):
            with self.assertRaises(ValueError):
                template_extras.register_template(bad, "x", ())

    # 本文が文字列でなければ ValueError
    def test_bad_body_raises(self):
        for bad in (None, ["{a}"], 1):
            with self.assertRaises(ValueError):
                template_extras.register_template("n", bad, ("a",))

    # 本文の {語} が語の一覧に無ければ ValueError
    def test_undeclared_slot_in_body_raises(self):
        with self.assertRaises(ValueError):
            template_extras.register_template("n", "{a}{b}", ("a",))

    # 語の一覧は文字列の並びでなければならない（文字列そのものや、文字列以外を含む列は拒否）
    def test_bad_slots_raises(self):
        for bad in ("a", ["a", 1], None):
            with self.assertRaises(ValueError):
                template_extras.register_template("n", "x", bad)


class RenderRowsTest(unittest.TestCase):
    # 正しい件は、件ごとに差し込んだ本文を、同じ順と件数で返す
    def test_render_rows_each_record(self):
        records = [
            {"題名": "春", "日付": "4月1日", "場面": "入学", "感じたこと": "うれしい"},
            {"題名": "夏", "日付": "7月", "場面": "祭り", "感じたこと": "楽しい"},
        ]
        result = template_extras.render_rows("思い出の文", records)
        self.assertEqual(len(result), 2)
        self.assertTrue(result[0].startswith("# 春\n"))
        self.assertIn("入学", result[0])
        self.assertTrue(result[1].startswith("# 夏\n"))
        self.assertIn("楽しい", result[1])

    # 空の記録の一覧は、空の本文の一覧を返す（境界）
    def test_render_rows_empty(self):
        self.assertEqual(template_extras.render_rows("手紙", []), [])

    # 余分な鍵のある件は、無視して差し込める
    def test_extra_keys_ignored(self):
        result = template_extras.render_rows("思い出の文", [{"題名": "a", "日付": "b", "場面": "c", "感じたこと": "d", "余分": "e"}])
        self.assertEqual(len(result), 1)

    # 差し込みの語が欠けた行は、行番号つきの ValueError（欠損の境界）
    def test_missing_slot_reports_row_number(self):
        records = [
            {"題名": "a", "日付": "b", "場面": "c", "感じたこと": "d"},
            {"題名": "a", "日付": "b", "場面": "c"},
        ]
        with self.assertRaises(ValueError) as ctx:
            template_extras.render_rows("思い出の文", records)
        self.assertIn("行 2", str(ctx.exception))

    # 値が None（欠損）の件も、文字列でないので行番号つきの ValueError
    def test_none_value_reports_row_number(self):
        with self.assertRaises(ValueError) as ctx:
            template_extras.render_rows("思い出の文", [{"題名": None, "日付": "b", "場面": "c", "感じたこと": "d"}])
        self.assertIn("行 1", str(ctx.exception))

    # 件が辞書でなければ、行番号つきの ValueError
    def test_non_dict_record_raises(self):
        with self.assertRaises(ValueError) as ctx:
            template_extras.render_rows("手紙", [{"宛名": "a", "季節の挨拶": "b", "本文": "c", "結びの言葉": "d", "差出人": "e"}, "x"])
        self.assertIn("行 2", str(ctx.exception))

    # 未知の名前は、件数が 0 件でも ValueError（境界）
    def test_unknown_name_raises(self):
        with self.assertRaises(ValueError):
            template_extras.render_rows("未知", [])
        with self.assertRaises(ValueError):
            template_extras.render_rows("未知", [{}])


class BodyLengthTest(unittest.TestCase):
    # 正しい例: 改行（LF・CR）を除いて文字数を数える
    def test_counts_without_newlines(self):
        self.assertEqual(template_extras.body_length("あい\nう\r\nえ"), 4)

    # 空の本文は 0（境界）
    def test_empty_is_zero(self):
        self.assertEqual(template_extras.body_length(""), 0)

    # 改行だけの本文も 0
    def test_only_newlines_is_zero(self):
        self.assertEqual(template_extras.body_length("\n\r\n"), 0)

    # 差し込みの語の {} も、文字として数える
    def test_slot_braces_counted(self):
        self.assertEqual(template_extras.body_length("{a}\n"), 3)

    # 文字列でなければ ValueError
    def test_non_string_raises(self):
        for bad in (None, 12, ["a"]):
            with self.assertRaises(ValueError):
                template_extras.body_length(bad)


if __name__ == "__main__":
    unittest.main()
