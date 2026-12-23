#!/usr/bin/env python3
# 文章の書式の既存の純粋関数 4 件（ふりがな・字幕 SRT・BibTeX・保護者の同意）の wire と、登録の registry（assist_ops_writing）の試験（unittest）。
# 正常系、必須キー欠落・型違い（ValueError）、params の型違い（TypeError）、中身の不正の伝播、params が変更されないこと、OP_NAME の値、registry の登録と InputError への変換を確かめる。
# {"責務":{"WireWritingTest":"四つの wire の run と OP_NAME が設計どおりで、不正な入力を TypeError・ValueError にすることを確かめ、registry が trainer.OPS に正しく並ぶことを確かめる"},
#  "処理":["ふりがなの変換と検査を確かめる","字幕の書き出しの形と検査を確かめる","BibTeX の形と検査を確かめる","保護者の同意の記録と検査を確かめる","registry の登録と InputError への変換を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wire_ruby_check as ruby  # noqa: E402
import wire_srt_out_check as srt  # noqa: E402
import wire_bibtex_out_check as bibtex  # noqa: E402
import wire_consent_check as consent  # noqa: E402
import assist_ops_writing  # noqa: E402
import trainer  # noqa: E402


# {"責務":"ふりがなの wire の振る舞いを確かめる","処理":["正常系の HTML を確かめる","欠落・型違い・params の型違いを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireRubyCheck(unittest.TestCase):
    # {"責務":"「漢字(かな)」が <ruby> になることを確かめる","処理":["組を一つ含む文字列を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_makes_ruby(self):
        self.assertEqual(
            ruby.run({"text": "漢字(かんじ)"}),
            {"html": "<ruby>漢字<rp>(</rp><rt>かんじ</rt><rp>)</rp></ruby>"},
        )

    # {"責務":"空の本文が空の HTML になることを確かめる","処理":["空の文字列を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_empty_text(self):
        self.assertEqual(ruby.run({"text": ""}), {"html": ""})

    # {"責務":"HTML の特殊文字がエスケープされることを確かめる","処理":["タグを含む本文を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_escapes_html(self):
        self.assertEqual(ruby.run({"text": "<b>"}), {"html": "&lt;b&gt;"})

    # {"責務":"text の欠落が ValueError になることを確かめる","処理":["空の dict を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "必要なキーがありません: text"):
            ruby.run({})

    # {"責務":"text が文字列でない時に ValueError になることを確かめる","処理":["数・None・list を text に入れて渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_wrong_type_text_raises_value_error(self):
        for bad in (1, None, ["漢字(かんじ)"]):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, "text は文字列"):
                    ruby.run({"text": bad})

    # {"責務":"params が dict でない時に TypeError になることを確かめる","処理":["list・None・文字列を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_non_dict_params_raises_type_error(self):
        for bad in ([], None, "text"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    ruby.run(bad)

    # {"責務":"OP_NAME の値を確かめる","処理":["定数の値を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_op_name(self):
        self.assertEqual(ruby.OP_NAME, "utility_ruby_op")


# {"責務":"字幕の書き出しの wire の振る舞いを確かめる","処理":["正常系の SRT を確かめる","欠落・型違い・中身の不正を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireSrtOutCheck(unittest.TestCase):
    # {"責務":"区間が SRT の形（番号・時刻・本文・空行）になることを確かめる","処理":["開始 0 秒・終了 1.5 秒の区間を一つ渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_builds_srt(self):
        result = srt.run({"cues": [{"start": 0, "end": 1.5, "text": "こんにちは"}]})
        self.assertEqual(result, {"srt": "1\n00:00:00,000 --> 00:00:01,500\nこんにちは\n"})

    # {"責務":"空の一覧が空の文字列になることを確かめる","処理":["空の list を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_empty_cues(self):
        self.assertEqual(srt.run({"cues": []}), {"srt": ""})

    # {"責務":"cues の欠落が ValueError になることを確かめる","処理":["空の dict を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_missing_cues_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "必要なキーがありません: cues"):
            srt.run({})

    # {"責務":"cues が list でない時に ValueError になることを確かめる","処理":["文字列・dict・数を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_wrong_type_cues_raises_value_error(self):
        for bad in ("cue", {"start": 0}, 3):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, "cues は list"):
                    srt.run({"cues": bad})

    # {"責務":"区間の中身の不正（終了が開始より前）が ValueError として伝わることを確かめる","処理":["終了が開始より前の区間を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_invalid_cue_propagates_value_error(self):
        with self.assertRaises(ValueError):
            srt.run({"cues": [{"start": 2, "end": 1, "text": "a"}]})

    # {"責務":"params が dict でない時に TypeError になることを確かめる","処理":["list・None を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_non_dict_params_raises_type_error(self):
        for bad in ([], None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    srt.run(bad)

    # {"責務":"params が変更されないことを確かめる","処理":["区間を含む params を複製して渡し、元と比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_does_not_mutate_params(self):
        params = {"cues": [{"start": 0, "end": 1, "text": "a"}]}
        original = copy.deepcopy(params)
        srt.run(params)
        self.assertEqual(params, original)

    # {"責務":"OP_NAME の値を確かめる","処理":["定数の値を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_op_name(self):
        self.assertEqual(srt.OP_NAME, "utility_srt_out_op")


# {"責務":"BibTeX の wire の振る舞いを確かめる","処理":["正常系の出力を確かめる","欠落・型違い・形式の不正を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireBibtexOutCheck(unittest.TestCase):
    # {"責務":"文献が BibTeX のエントリになることを確かめる","処理":["著者を含む一件を渡し、author・title・year の行を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_builds_bibtex(self):
        entry = {"key": "k1", "type": "article", "title": "題名", "year": 2026, "authors": ["甲", "乙"]}
        out = bibtex.run({"entries": [entry]})["bibtex"]
        self.assertIn("@article{k1,", out)
        self.assertIn("author = {甲 and 乙},", out)
        self.assertIn("title = {題名},", out)
        self.assertIn("year = {2026},", out)

    # {"責務":"空の一覧が空の文字列になることを確かめる","処理":["空の list を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_empty_entries(self):
        self.assertEqual(bibtex.run({"entries": []}), {"bibtex": ""})

    # {"責務":"authors を省くと author の行が出ないことを確かめる","処理":["authors の無い一件を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_without_authors_has_no_author_line(self):
        out = bibtex.run({"entries": [{"key": "k2", "type": "book", "title": "t", "year": "2020"}]})["bibtex"]
        self.assertNotIn("author =", out)

    # {"責務":"必須項目の欠落が ValueError になることを確かめる","処理":["title を欠いた一件を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_missing_item_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "必要な項目がありません: title"):
            bibtex.run({"entries": [{"key": "k", "type": "article", "year": 2020}]})

    # {"責務":"文献が dict でない時に ValueError になることを確かめる","処理":["文字列の一件を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_non_dict_entry_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "dict で指定"):
            bibtex.run({"entries": ["k"]})

    # {"責務":"year が真偽値・list の時に ValueError になることを確かめる","処理":["true と list を year に入れて渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_wrong_type_year_raises_value_error(self):
        for bad in (True, [2020]):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, "year は文字列か整数"):
                    bibtex.run({"entries": [{"key": "k", "type": "article", "title": "t", "year": bad}]})

    # {"責務":"authors が文字列の list でない時に ValueError になることを確かめる","処理":["文字列を authors に入れて渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_wrong_type_authors_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "authors は文字列の list"):
            bibtex.run({"entries": [{"key": "k", "type": "article", "title": "t", "year": 2020, "authors": "甲"}]})

    # {"責務":"key の形式不正が bibtex_out の ValueError として伝わることを確かめる","処理":["空白を含む key を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_invalid_key_propagates_value_error(self):
        with self.assertRaises(ValueError):
            bibtex.run({"entries": [{"key": "a b", "type": "article", "title": "t", "year": 2020}]})

    # {"責務":"entries の欠落と型違いが ValueError、params の型違いが TypeError になることを確かめる","処理":["空の dict・文字列の entries・list の params を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_missing_and_type_errors(self):
        with self.assertRaisesRegex(ValueError, "必要なキーがありません: entries"):
            bibtex.run({})
        with self.assertRaisesRegex(ValueError, "entries は list"):
            bibtex.run({"entries": "k"})
        with self.assertRaises(TypeError):
            bibtex.run([])

    # {"責務":"OP_NAME の値を確かめる","処理":["定数の値を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_op_name(self):
        self.assertEqual(bibtex.OP_NAME, "utility_bibtex_out_op")


# {"責務":"保護者の同意の wire の振る舞いを確かめる","処理":["正常系の記録を確かめる","欠落・型違い・役割の語の不正を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireConsentCheck(unittest.TestCase):
    # {"責務":"記録が役割の語・範囲・日時の三つで返ることを確かめる","処理":["正しい三つの値を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_records_consent(self):
        result = consent.run({"guardian": "保護者", "scope": "写真", "at": "2026-01-01T10:00:00"})
        self.assertEqual(result, {"record": {"guardian": "保護者", "scope": "写真", "at": "2026-01-01T10:00:00"}})

    # {"責務":"キーの欠落が ValueError になることを確かめる","処理":["scope と at を欠いた dict を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_missing_keys_raise_value_error(self):
        with self.assertRaisesRegex(ValueError, "必要なキーがありません: scope, at"):
            consent.run({"guardian": "保護者"})

    # {"責務":"値の型違いが ValueError になることを確かめる","処理":["scope に数を入れて渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_wrong_type_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "scope は文字列"):
            consent.run({"guardian": "保護者", "scope": 1, "at": "2026-01-01T10:00:00"})

    # {"責務":"氏名らしい役割の語が consent の ValueError として伝わることを確かめる","処理":["数字を含む guardian を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_personal_guardian_propagates_value_error(self):
        with self.assertRaises(ValueError):
            consent.run({"guardian": "保護者1", "scope": "写真", "at": "2026-01-01T10:00:00"})

    # {"責務":"params が dict でない時に TypeError になることを確かめる","処理":["None を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            consent.run(None)

    # {"責務":"OP_NAME の値を確かめる","処理":["定数の値を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_op_name(self):
        self.assertEqual(consent.OP_NAME, "utility_consent_op")


# {"責務":"registry（assist_ops_writing）の登録と例外の変換を確かめる","処理":["四つの op 名が OPS に入ることを確かめる","ValueError が trainer.InputError に変わることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestAssistOpsWriting(unittest.TestCase):
    # {"責務":"四つの op 名が登録されていることを確かめる","処理":["OPS の鍵の集合を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_registry_keys(self):
        self.assertEqual(
            set(assist_ops_writing.OPS),
            {"utility_ruby_op", "utility_srt_out_op", "utility_bibtex_out_op", "utility_consent_op"},
        )

    # {"責務":"検査の誤りが InputError になり、正常な入力は結果を返すことを確かめる","処理":["空の辞書で ruby の op を呼ぶ","正しい入力で ruby の op を呼ぶ"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_wrapped_op_converts_errors(self):
        with self.assertRaises(trainer.InputError):
            assist_ops_writing.OPS["utility_ruby_op"]({})
        self.assertEqual(assist_ops_writing.OPS["utility_ruby_op"]({"text": "a"}), {"html": "a"})


if __name__ == "__main__":
    unittest.main()
