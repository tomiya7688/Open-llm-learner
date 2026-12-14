# 季節の菓子の暦（U2308）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"季節の語の取り出し・期間の集約・不正な入力の拒否を確かめる"},
#  "処理":["月の語と表示文の結果を確かめる","語の一覧がコピーであることを確かめる","範囲の重複除去と年またぎを確かめる","不正な日付・暦・期間が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import season_tools as st

# 試験に使う小さな暦（月から語の一覧への対応）
CALENDAR = {
    "1": ["若菜"],
    "2": ["梅"],
    "3": ["桜餅", "花びら"],
    "4": ["桜"],
    "12": ["柚子", "若菜"],
}


# {"責務":{"SeasonToolsTest":"season_tools の関数の結果と拒否の動作を検査する unittest の試験群"}}
class SeasonToolsTest(unittest.TestCase):

    # {"責務":{"test_season_word_basic":"日付の月に対応する語と表示文が正しく返ることを確かめる"}}
    def test_season_word_basic(self):
        r = st.season_word("2026-03-05", CALENDAR)
        self.assertEqual(r["month"], 3)
        self.assertEqual(r["words"], ["桜餅", "花びら"])
        self.assertEqual(r["display"], "桜餅、花びら")

    # {"責務":{"test_season_word_single":"語が 1 つの月の表示文が語そのものになることを確かめる"}}
    def test_season_word_single(self):
        r = st.season_word("2026-02-28", CALENDAR)
        self.assertEqual(r["display"], "梅")

    # {"責務":{"test_season_word_returns_copy":"返された語の一覧を変えても暦が変わらないことを確かめる"}}
    def test_season_word_returns_copy(self):
        calendar = {"3": ["桜餅"]}
        r = st.season_word("2026-03-01", calendar)
        r["words"].append("変更")
        self.assertEqual(calendar["3"], ["桜餅"])

    # {"責務":{"test_season_word_leap_day":"うるう日が実在する日付として扱われることを確かめる"}}
    def test_season_word_leap_day(self):
        r = st.season_word("2024-02-29", CALENDAR)
        self.assertEqual(r["month"], 2)

    # {"責務":{"test_season_word_missing_month":"暦に月の表がない場合に ValueError になることを確かめる"}}
    def test_season_word_missing_month(self):
        with self.assertRaises(ValueError):
            st.season_word("2026-05-01", CALENDAR)

    # {"責務":{"test_season_word_bad_format":"日付の形式が不正な場合に ValueError になることを確かめる"}}
    def test_season_word_bad_format(self):
        for bad in ["2026/03/05", "2026-3-5", "2026-02-30", "2026-13-01", "", 20260305]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    st.season_word(bad, CALENDAR)

    # {"責務":{"test_calendar_invalid":"空・dict でない・形式が不正な暦が ValueError になることを確かめる"}}
    def test_calendar_invalid(self):
        for bad in [{}, [], None, {"13": ["x"]}, {"3": []}, {"3": "桜"}, {"3": [""]}]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    st.season_word("2026-03-05", bad)

    # {"責務":{"test_words_for_range_single_month":"期間が 1 か月の範囲に収まる場合の結果を確かめる"}}
    def test_words_for_range_single_month(self):
        self.assertEqual(st.words_for_range("2026-03-01", "2026-03-31", CALENDAR), ["桜餅", "花びら"])

    # {"責務":{"test_words_for_range_dedupe_across_years":"年をまたぐ期間で語が重複なしに集まることを確かめる"}}
    def test_words_for_range_dedupe_across_years(self):
        # 12 月と 1 月の両方に「若菜」があるので 1 つだけ残る
        r = st.words_for_range("2025-12-15", "2026-01-10", CALENDAR)
        self.assertEqual(r, ["柚子", "若菜"])

    # {"責務":{"test_words_for_range_order":"初出の順に語が並ぶことを確かめる"}}
    def test_words_for_range_order(self):
        r = st.words_for_range("2026-02-01", "2026-04-30", CALENDAR)
        self.assertEqual(r, ["梅", "桜餅", "花びら", "桜"])

    # {"責務":{"test_words_for_range_start_after_end":"開始が終了より後の期間が ValueError になることを確かめる"}}
    def test_words_for_range_start_after_end(self):
        with self.assertRaises(ValueError):
            st.words_for_range("2026-04-01", "2026-03-01", CALENDAR)

    # {"責務":{"test_words_for_range_missing_month":"期間内に暦の無い月があると ValueError になることを確かめる"}}
    def test_words_for_range_missing_month(self):
        with self.assertRaises(ValueError):
            st.words_for_range("2026-03-01", "2026-06-01", CALENDAR)

    # {"責務":{"test_words_for_range_bad_input":"不正な日付や空の暦が ValueError になることを確かめる"}}
    def test_words_for_range_bad_input(self):
        with self.assertRaises(ValueError):
            st.words_for_range("2026-1-1", "2026-03-01", CALENDAR)
        with self.assertRaises(ValueError):
            st.words_for_range("2026-03-01", "2026-03-31", {})


if __name__ == "__main__":
    unittest.main()
