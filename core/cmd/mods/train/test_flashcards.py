import unittest

from flashcards import parse_flashcards_csv, write_flashcards_csv


# {
#   "責務": {"TestParseFlashcardsCsv": "parse_flashcards_csv の読み取りと不備の検出を確かめる"},
#   "処理": ["正しい行の読み取りを確かめる", "メモ列が無い場合を確かめる", "不備の行番号と理由を確かめる", "見出しと型の拒否を確かめる"]
# }
class TestParseFlashcardsCsv(unittest.TestCase):

    # {
    #   "責務": {"test_reads_cards_with_note": "表・裏・メモの見出しの行を読む"},
    #   "処理": ["メモ付きの CSV を読む", "カードと不備が期待どおりになることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_reads_cards_with_note(self):
        text = "表,裏,メモ\napple,りんご,果物\ncat,猫,\n"
        result = parse_flashcards_csv(text)
        self.assertEqual(
            result,
            {
                "cards": [
                    {"front": "apple", "back": "りんご", "note": "果物"},
                    {"front": "cat", "back": "猫", "note": ""},
                ],
                "problems": [],
            },
        )

    # {
    #   "責務": {"test_note_column_is_optional": "メモの見出しが無くても読めて、メモは空になる"},
    #   "処理": ["メモ無しの CSV を読む", "note が空文字になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_note_column_is_optional(self):
        result = parse_flashcards_csv("表,裏\ndog,犬\n")
        self.assertEqual(result["cards"], [{"front": "dog", "back": "犬", "note": ""}])

    # {
    #   "責務": {"test_reports_empty_front_or_back": "表か裏が空の行を不備として、1 始まりの物理行番号で記録する"},
    #   "処理": ["見出しと 3 つのデータ行（表が空、裏が空、両方空）を読む", "行番号が 2, 3, 4 になることを確かめる", "正しい行はカードに入ることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_reports_empty_front_or_back(self):
        text = "表,裏,メモ\n,犬,a\napple,,b\n,,c\nfish,魚,d\n"
        result = parse_flashcards_csv(text)
        self.assertEqual(result["cards"], [{"front": "fish", "back": "魚", "note": "d"}])
        self.assertEqual(
            result["problems"],
            [
                {"line": 2, "reason": "表が空です"},
                {"line": 3, "reason": "裏が空です"},
                {"line": 4, "reason": "表と裏が空です"},
            ],
        )

    # {
    #   "責務": {"test_quoted_newline_is_one_record": "引用符の中の改行を 1 つのレコードとして読み、後の行番号を正しく数える"},
    #   "処理": ["改行を含む項目を入れる", "カードの値が保たれることを確かめる", "後の不備の行番号が物理行で数えられることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_quoted_newline_is_one_record(self):
        text = '表,裏,メモ\n"line1\nline2",説明,\n,空,\n'
        result = parse_flashcards_csv(text)
        self.assertEqual(result["cards"], [{"front": "line1\nline2", "back": "説明", "note": ""}])
        self.assertEqual(result["problems"], [{"line": 4, "reason": "表が空です"}])

    # {
    #   "責務": {"test_strips_bom_and_spaces": "BOM と見出し・項目の前後の空白を除いて読む"},
    #   "処理": ["BOM 付きの見出しと空白の多い項目を読む", "前後の空白が除かれることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_strips_bom_and_spaces(self):
        text = "﻿表, 裏 ,メモ\n apple , りんご , 果物 \n"
        result = parse_flashcards_csv(text)
        self.assertEqual(result["cards"], [{"front": "apple", "back": "りんご", "note": "果物"}])

    # {
    #   "責務": {"test_rejects_missing_headers": "表か裏の見出しが無い、または見出し行が無い入力を拒否する"},
    #   "処理": ["裏が無い見出し、表が無い見出し、空の文字列を入れる", "ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_missing_headers(self):
        for text in ["表,メモ\napple,x\n", "裏,メモ\nりんご,x\n", ""]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_flashcards_csv(text)

    # {
    #   "責務": {"test_rejects_non_string": "文字列でない入力を拒否する"},
    #   "処理": ["バイト列と None を入れる", "ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_non_string(self):
        for value in ["表,裏\n".encode("utf-8"), None, ["表,裏"]]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_flashcards_csv(value)

    # 見出しだけの入力（本文が空）は、カードも不備も無い結果になることを確かめる
    def test_empty_body_gives_no_cards(self):
        for text in ["表,裏,メモ\n", "表,裏", "表,裏,メモ"]:
            with self.subTest(text=text):
                self.assertEqual(parse_flashcards_csv(text), {"cards": [], "problems": []})

    # データ行がメモの欄より短い場合、メモは空になり、カードとして読めることを確かめる
    def test_short_row_gives_empty_note(self):
        result = parse_flashcards_csv("表,裏,メモ\napple,りんご\n")
        self.assertEqual(result["cards"], [{"front": "apple", "back": "りんご", "note": ""}])
        self.assertEqual(result["problems"], [])

    # 引用符で囲まれた項目の中の二重引用符が一つに戻ることを確かめる
    def test_quote_inside_field_is_unescaped(self):
        result = parse_flashcards_csv('表,裏\n"say ""hi""",訳\n')
        self.assertEqual(result["cards"], [{"front": 'say "hi"', "back": "訳", "note": ""}])

    # 空白だけの表は前後の空白を除いて空と同じ扱いになり、不備として行番号つきで記録されることを確かめる
    def test_whitespace_only_front_is_problem(self):
        result = parse_flashcards_csv("表,裏,メモ\n  ,x,a\n")
        self.assertEqual(result["cards"], [])
        self.assertEqual(result["problems"], [{"line": 2, "reason": "表が空です"}])


# {
#   "責務": {"TestWriteFlashcardsCsv": "write_flashcards_csv の書き出しと読み直しの一致を確かめる"},
#   "処理": ["見出しの形を確かめる", "改行と引用符の扱いを確かめる", "読み直しで元に戻ることを確かめる", "不正な入力の拒否を確かめる"]
# }
class TestWriteFlashcardsCsv(unittest.TestCase):

    # {
    #   "責務": {"test_header_and_rows": "見出し 表,裏,メモ と各カードの行を書く"},
    #   "処理": ["カードを 1 件書く", "見出しと行が期待どおりになることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_header_and_rows(self):
        text = write_flashcards_csv([{"front": "apple", "back": "りんご", "note": "果物"}])
        self.assertEqual(text, "表,裏,メモ\napple,りんご,果物\n")

    # {
    #   "責務": {"test_quotes_comma_quote_and_newline": "カンマ・引用符・改行を含む項目を csv の規則で囲む"},
    #   "処理": ["特殊文字を含む項目を書く", "囲みと二重引用符のエスケープを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_quotes_comma_quote_and_newline(self):
        text = write_flashcards_csv([{"front": 'a,"b"', "back": "1\n2", "note": ""}])
        self.assertEqual(text, '表,裏,メモ\n"a,""b""","1\n2",\n')

    # {
    #   "責務": {"test_round_trip": "書いた CSV を読み直すと元のカードに戻る"},
    #   "処理": ["特殊文字を含むカードを書く", "読み直して同じカードになることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_round_trip(self):
        cards = [
            {"front": 'a,"b"', "back": "1\n2", "note": "メモ"},
            {"front": "猫", "back": "cat", "note": ""},
        ]
        result = parse_flashcards_csv(write_flashcards_csv(cards))
        self.assertEqual(result, {"cards": cards, "problems": []})

    # {
    #   "責務": {"test_missing_note_written_empty": "メモの無いカードはメモ欄を空にして書く"},
    #   "処理": ["メモ無しのカードを書く", "最後の欄が空になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_missing_note_written_empty(self):
        text = write_flashcards_csv([{"front": "dog", "back": "犬"}])
        self.assertEqual(text, "表,裏,メモ\ndog,犬,\n")

    # {
    #   "責務": {"test_rejects_bad_input": "列でない入力、dict でないカード、文字列でない項目を拒否する"},
    #   "処理": ["列でない値を入れる", "dict でないカードを入れる", "文字列でない項目を入れる", "ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            write_flashcards_csv({"front": "a"})
        with self.assertRaises(ValueError):
            write_flashcards_csv(["apple"])
        with self.assertRaises(ValueError):
            write_flashcards_csv([{"front": 1, "back": "x"}])


    # カードが空の列なら見出しだけを書き、読み直しても空の結果になることを確かめる
    def test_empty_cards_write_header_only(self):
        text = write_flashcards_csv([])
        self.assertEqual(text, "表,裏,メモ\n")
        self.assertEqual(parse_flashcards_csv(text), {"cards": [], "problems": []})

    # 引用符・改行・カンマ・メモの特殊文字を含むカードを書いて読み直しても一致することを確かめる
    def test_round_trip_with_special_characters_in_note(self):
        cards = [
            {"front": "x,y", "back": '"q"\nz', "note": 'a"b'},
            {"front": "犬", "back": "dog", "note": "改行\n含む"},
        ]
        result = parse_flashcards_csv(write_flashcards_csv(cards))
        self.assertEqual(result, {"cards": cards, "problems": []})


if __name__ == "__main__":
    unittest.main()
