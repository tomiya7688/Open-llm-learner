# その他（U2208）の部品の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"OtherToolsTest":"ISBN・EAN の検査、抽選、採点、在庫、アレルギー、飼料、字幕、宛名の各部品の振る舞いを確かめる"},
#  "補足":["python3 -m unittest test_other_tools -q で実行する"]}

import unittest

from other_tools import (
    check_allergens,
    check_feed_blend,
    draw_lottery,
    ean_check,
    ean_check_digit,
    grade_quiz,
    isbn10_check_digit,
    isbn13_check_digit,
    isbn_check,
    mail_merge,
    shift_subtitles,
    summarize_inventory,
)


# {"責務":{"OtherToolsTest":"U2208 の各部品が仕様どおりに検査・集計・照合するかを確かめる試験の集まり"}}
class OtherToolsTest(unittest.TestCase):
    # {"責務":{"test_isbn10_check_digit":"ISBN-10 の検査数字が既知の値と一致し、10 の時は X になる"}}
    def test_isbn10_check_digit(self):
        self.assertEqual(isbn10_check_digit("030640615"), "2")
        self.assertEqual(isbn10_check_digit("080442957"), "X")

    # {"責務":{"test_isbn13_check_digit":"ISBN-13 の検査数字が既知の値と一致する"}}
    def test_isbn13_check_digit(self):
        self.assertEqual(isbn13_check_digit("978030640615"), "7")

    # {"責務":{"test_isbn_check_valid_10_and_13":"有効な ISBN-10 と ISBN-13 を検査し、相互に変換する"}}
    def test_isbn_check_valid_10_and_13(self):
        r = isbn_check("0-306-40615-2")
        self.assertTrue(r["内訳"]["有効"])
        self.assertEqual(r["内訳"]["変換後"], "9780306406157")
        r13 = isbn_check("978-0-306-40615-7")
        self.assertTrue(r13["内訳"]["有効"])
        self.assertEqual(r13["内訳"]["変換後"], "0306406152")

    # {"責務":{"test_isbn_check_x_digit":"検査数字が X の ISBN-10 を有効と判定する"}}
    def test_isbn_check_x_digit(self):
        self.assertTrue(isbn_check("0-8044-2957-X")["内訳"]["有効"])

    # {"責務":{"test_isbn_check_invalid":"検査数字が違う ISBN は無効と表示し、変換しない"}}
    def test_isbn_check_invalid(self):
        r = isbn_check("0306406153")
        self.assertFalse(r["内訳"]["有効"])
        self.assertIsNone(r["内訳"]["変換後"])
        self.assertIn("無効", r["表示"])

    # {"責務":{"test_isbn_check_rejects_bad_input":"桁数の誤り・数字以外・型の誤りは ValueError になる"}}
    def test_isbn_check_rejects_bad_input(self):
        for bad in ["12345", "030640615A", "97803064061", None, 9780306406157]:
            with self.assertRaises(ValueError):
                isbn_check(bad)

    # {"責務":{"test_ean_check_digit":"EAN-13 と EAN-8 の検査数字が既知の値と一致する"}}
    def test_ean_check_digit(self):
        self.assertEqual(ean_check_digit("400638133393"), "1")
        self.assertEqual(ean_check_digit("9638507"), "4")

    # {"責務":{"test_ean_check_valid_and_invalid":"有効な JAN と EAN-8 を有効、末尾を変えたものを無効と判定する"}}
    def test_ean_check_valid_and_invalid(self):
        self.assertTrue(ean_check("4006381333931")["内訳"]["有効"])
        self.assertTrue(ean_check("96385074")["内訳"]["有効"])
        self.assertFalse(ean_check("4006381333932")["内訳"]["有効"])

    # {"責務":{"test_ean_check_rejects_bad_length":"8 桁・13 桁以外の入力は ValueError になる"}}
    def test_ean_check_rejects_bad_length(self):
        with self.assertRaises(ValueError):
            ean_check("12345")
        with self.assertRaises(ValueError):
            ean_check_digit("12345")

    # {"責務":{"test_lottery_is_deterministic":"同じ種なら同じ当選者になり、当選数と重複が正しい"}}
    def test_lottery_is_deterministic(self):
        entries = [f"n{i}" for i in range(20)]
        a = draw_lottery(entries, 5, seed=42)
        b = draw_lottery(entries, 5, seed=42)
        self.assertEqual(a, b)
        self.assertEqual(len(a["当選"]), 5)
        self.assertEqual(len(set(a["当選"])), 5)
        self.assertEqual(sorted(a["当選"] + a["落選"]), sorted(entries))

    # {"責務":{"test_lottery_is_fair_over_seeds":"各申込の当選確率がほぼ等しい（種を変えた多数回の抽選で偏らない）"}}
    def test_lottery_is_fair_over_seeds(self):
        entries = ["a", "b", "c", "d"]
        counts = {e: 0 for e in entries}
        trials = 2000
        for seed in range(trials):
            counts[draw_lottery(entries, 1, seed)["当選"][0]] += 1
        # 理論値は 500。大きく外れていないことを確かめる
        for c in counts.values():
            self.assertGreater(c, 400)
            self.assertLess(c, 600)

    # {"責務":{"test_lottery_edges":"当選数 0 と全員当選、および不正な入力の検査を確かめる"}}
    def test_lottery_edges(self):
        self.assertEqual(draw_lottery(["x", "y"], 0, 1)["当選"], [])
        self.assertEqual(sorted(draw_lottery(["x", "y"], 2, 1)["当選"]), ["x", "y"])
        with self.assertRaises(ValueError):
            draw_lottery(["x", "x"], 1, 1)
        with self.assertRaises(ValueError):
            draw_lottery(["x"], 2, 1)
        with self.assertRaises(ValueError):
            draw_lottery([], 0, 1)
        with self.assertRaises(ValueError):
            draw_lottery(["x"], 1, -1)

    # {"責務":{"test_grade_quiz_scores":"正解・不正解・未回答を区別し、配点で得点を出す"}}
    def test_grade_quiz_scores(self):
        key = {"q1": "A", "q2": ["B", "D"], "q3": "C"}
        r = grade_quiz(key, {"q1": "a", "q2": ["D", "B"], "q3": "B"}, points={"q1": 2, "q2": 3, "q3": 5})
        self.assertEqual(r["得点"], 5)
        self.assertEqual(r["満点"], 10)
        self.assertEqual(r["正解数"], 2)
        status = {x["id"]: x["正誤"] for x in r["結果"]}
        self.assertEqual(status, {"q1": "正解", "q2": "正解", "q3": "不正解"})

    # {"責務":{"test_grade_quiz_unanswered_and_default_points":"未回答は不正解扱いで、配点省略時は全問1点"}}
    def test_grade_quiz_unanswered_and_default_points(self):
        r = grade_quiz({"q1": "A", "q2": "B"}, {"q1": "A"})
        self.assertEqual(r["得点"], 1)
        self.assertEqual(r["満点"], 2)
        self.assertEqual(r["結果"][1]["正誤"], "未回答")

    # {"責務":{"test_grade_quiz_rejects_bad_input":"正解のない問題への回答や不正な配点を ValueError にする"}}
    def test_grade_quiz_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            grade_quiz({"q1": "A"}, {"q9": "A"})
        with self.assertRaises(ValueError):
            grade_quiz({"q1": "A"}, {}, points={"q1": -1})
        with self.assertRaises(ValueError):
            grade_quiz({}, {})

    # {"責務":{"test_summarize_inventory_totals":"品目ごとに入庫・出庫・調整を集計し、期末を求める"}}
    def test_summarize_inventory_totals(self):
        moves = [
            {"品目": "米", "種類": "入庫", "数量": 10},
            {"品目": "米", "種類": "出庫", "数量": 4},
            {"品目": "米", "種類": "調整", "数量": -1},
            {"品目": "塩", "種類": "入庫", "数量": 3},
        ]
        r = summarize_inventory(moves, opening={"米": 2})
        self.assertEqual(r["内訳"]["品目"]["米"], {"入庫": 10, "出庫": 4, "調整": -1, "期首": 2, "期末": 7})
        self.assertEqual(r["内訳"]["品目"]["塩"]["期末"], 3)
        self.assertEqual(r["内訳"]["不足"], [])

    # {"責務":{"test_summarize_inventory_shortage":"残高が 0 未満になった移動を不足として記録する"}}
    def test_summarize_inventory_shortage(self):
        r = summarize_inventory([{"品目": "油", "種類": "出庫", "数量": 2}])
        self.assertEqual(r["内訳"]["不足"], [{"品目": "油", "移動番号": 0, "残高": -2}])

    # {"責務":{"test_summarize_inventory_rejects_bad_input":"未知の種類や負の入出庫を ValueError にする"}}
    def test_summarize_inventory_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            summarize_inventory([{"品目": "油", "種類": "持出", "数量": 1}])
        with self.assertRaises(ValueError):
            summarize_inventory([{"品目": "油", "種類": "入庫", "数量": -1}])

    # {"責務":{"test_check_allergens_matches":"原材料の語を照合し、該当する物質と一致した語を返す"}}
    def test_check_allergens_matches(self):
        master = {"小麦": ["小麦粉", "小麦"], "卵": ["卵"], "乳": ["牛乳", "乳"]}
        r = check_allergens("小麦粉、砂糖、ＮＦＫＣ全角の卵、食塩", master)
        # 「小麦粉」は「小麦」を部分として含むため、両方の語が一致する
        self.assertEqual(r["内訳"], {"小麦": ["小麦粉", "小麦"], "卵": ["卵"]})
        self.assertIn("小麦", r["表示"])

    # {"責務":{"test_check_allergens_none":"該当する語がなければ「該当なし」を返す"}}
    def test_check_allergens_none(self):
        r = check_allergens("砂糖、水", {"卵": ["卵"]})
        self.assertEqual(r["内訳"], {})
        self.assertEqual(r["表示"], "該当なし")

    # {"責務":{"test_check_allergens_rejects_bad_input":"空の表や空の語を ValueError にする"}}
    def test_check_allergens_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            check_allergens("卵", {})
        with self.assertRaises(ValueError):
            check_allergens("卵", {"卵": [""]})

    # {"責務":{"test_check_feed_blend_pass":"合計が 100 で上下限の範囲内なら合格になる"}}
    def test_check_feed_blend_pass(self):
        r = check_feed_blend({"とうもろこし": 60.5, "大豆粕": 39.5}, {"大豆粕": (30, 40)})
        self.assertTrue(r["内訳"]["合計が100か"])
        self.assertEqual(r["内訳"]["範囲外"], [])
        self.assertIn("合格", r["表示"])

    # {"責務":{"test_check_feed_blend_fail":"合計が 100 でない、または範囲外の原料を不合格にする"}}
    def test_check_feed_blend_fail(self):
        r = check_feed_blend({"a": 60, "b": 30}, {"b": (35, 40)})
        self.assertFalse(r["内訳"]["合計が100か"])
        self.assertEqual(len(r["内訳"]["範囲外"]), 1)
        self.assertIn("不合格", r["表示"])

    # {"責務":{"test_check_feed_blend_decimal_exact":"小数の誤差で合計が 100 から外れないことを確かめる"}}
    def test_check_feed_blend_decimal_exact(self):
        r = check_feed_blend({"a": 0.1, "b": 0.2, "c": 99.7})
        self.assertTrue(r["内訳"]["合計が100か"])

    # {"責務":{"test_check_feed_blend_rejects_bad_input":"負の割合や上限が下限より小さい入力を ValueError にする"}}
    def test_check_feed_blend_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            check_feed_blend({"a": -1, "b": 101})
        with self.assertRaises(ValueError):
            check_feed_blend({"a": 100}, {"a": (50, 10)})

    # {"責務":{"test_shift_subtitles_forward_and_back":"字幕の時間を正負にずらし、番号と本文を保つ"}}
    def test_shift_subtitles_forward_and_back(self):
        srt = "1\n00:00:01,000 --> 00:00:02,500\nこんにちは\n\n2\n00:01:00,000 --> 00:01:03,250\n元気ですか\n"
        r = shift_subtitles(srt, 1500)
        self.assertEqual(
            r["内訳"]["字幕"],
            "1\n00:00:02,500 --> 00:00:04,000\nこんにちは\n\n2\n00:01:01,500 --> 00:01:04,750\n元気ですか\n",
        )
        self.assertEqual(r["内訳"]["件数"], 2)
        back = shift_subtitles(r["内訳"]["字幕"], -1500)
        self.assertEqual(back["内訳"]["字幕"], srt)

    # {"責務":{"test_shift_subtitles_negative_fails_whole":"0 より前になる字幕があれば ValueError にする"}}
    def test_shift_subtitles_negative_fails_whole(self):
        srt = "1\n00:00:00,500 --> 00:00:01,000\nA\n\n2\n00:00:05,000 --> 00:00:06,000\nB\n"
        with self.assertRaises(ValueError):
            shift_subtitles(srt, -1000)

    # {"責務":{"test_shift_subtitles_rejects_bad_format":"時間の書式や番号が不正な字幕を ValueError にする"}}
    def test_shift_subtitles_rejects_bad_format(self):
        with self.assertRaises(ValueError):
            shift_subtitles("1\n00:00:01.000 --> 00:00:02,000\nA\n", 0)
        with self.assertRaises(ValueError):
            shift_subtitles("x\n00:00:01,000 --> 00:00:02,000\nA\n", 0)

    # {"責務":{"test_mail_merge_renders_each_record":"欄の値を置き換え、記録の数だけ文書を作る"}}
    def test_mail_merge_renders_each_record(self):
        tpl = "{{名前}} 様\n{{ 番号 }} 番の方へ"
        r = mail_merge(tpl, [{"名前": "山田", "番号": 1}, {"名前": "佐藤", "番号": 2}])
        self.assertEqual(r["内訳"], ["山田 様\n1 番の方へ", "佐藤 様\n2 番の方へ"])
        self.assertEqual(r["表示"], "2 件の文書を作成しました")

    # {"責務":{"test_mail_merge_missing_field":"記録に欄がない時は ValueError にする"}}
    def test_mail_merge_missing_field(self):
        with self.assertRaises(ValueError):
            mail_merge("{{名前}}", [{"住所": "x"}])


if __name__ == "__main__":
    unittest.main()
