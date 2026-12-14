# 文書と書式（doc_tools.py）の試験。書式の差し込み・条文の参照番号の正規化・点検期限の警告を確かめる。
# {"責務":{"module":"doc_tools.py の公開の関数を unittest で確かめる"},
#  "処理":["差し込みの結果を完全一致で比べる","条文の参照番号は、正しい形と不正な形を分けて確かめる","点検期限は、区分の境界と表示の文字列を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{}}
import datetime
import unittest

import doc_tools


# {"責務":{"DocToolsTest":"書式の差し込み・条文の参照番号・点検期限の警告を試験する"},
#  "処理":["各試験は doc_tools の公開の関数だけを呼ぶ"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{}}
class DocToolsTest(unittest.TestCase):
    # 書式の一覧が七つで、名前が仕様どおりであることを確かめる
    def test_format_names_count_and_content(self):
        names = doc_tools.list_format_names()
        self.assertEqual(len(names), 7)
        self.assertEqual(
            set(names),
            {"伝票", "仕訳の一覧", "訪問記録", "施術記録", "台本のト書き", "年譜", "事実確認の記録"},
        )

    # 各書式の差し込みの語が、本文の {語} と一致することを確かめる
    def test_declared_slots_match_body(self):
        for name in doc_tools.list_format_names():
            body = doc_tools.DOC_TEMPLATES[name]["body"]
            found = set(doc_tools._SLOT_RE.findall(body))
            self.assertEqual(found, set(doc_tools.DOC_TEMPLATES[name]["slots"]), name)

    # 差し込みの結果が、本文の語を値に置き換えたものと完全に一致することを確かめる
    def test_render_document_substitutes_values(self):
        out = doc_tools.render_document("年譜", {"氏名": "山田", "年譜": "1990年 生まれ"})
        self.assertEqual(out, "# 年譜\n\n氏名：山田\n\n1990年 生まれ\n")

    # 余分な鍵は無視され、差し込んだ値の中の {語} は再び置き換えられないことを確かめる
    def test_extra_keys_ignored_and_values_not_rescanned(self):
        out = doc_tools.render_document("年譜", {"氏名": "{年譜}", "年譜": "本文", "余分": "x"})
        self.assertEqual(out, "# 年譜\n\n氏名：{年譜}\n\n本文\n")

    # 差し込みの語が欠けた時、値が文字列でない時、values が辞書でない時は ValueError になることを確かめる
    def test_render_document_rejects_bad_values(self):
        with self.assertRaises(ValueError):
            doc_tools.render_document("年譜", {"氏名": "山田"})
        with self.assertRaises(ValueError):
            doc_tools.render_document("年譜", {"氏名": "山田", "年譜": 5})
        with self.assertRaises(ValueError):
            doc_tools.render_document("年譜", ["氏名"])

    # 未知の書式の名前は ValueError になることを確かめる
    def test_render_document_rejects_unknown_name(self):
        with self.assertRaises(ValueError):
            doc_tools.render_document("存在しない", {})
        with self.assertRaises(ValueError):
            doc_tools.render_document(None, {})

    # 半角の条文の参照番号が、そのまま正規化されることを確かめる
    def test_article_ref_normal_forms(self):
        self.assertEqual(
            doc_tools.normalize_article_ref("第12条第2項"),
            {"表示": "第12条第2項", "条": 12, "項": 2},
        )
        self.assertEqual(
            doc_tools.normalize_article_ref("第3条"),
            {"表示": "第3条", "条": 3, "項": None},
        )

    # 全角の数字・空白・先頭の0が整えられて正規化されることを確かめる
    def test_article_ref_normalizes_width_and_spaces(self):
        self.assertEqual(
            doc_tools.normalize_article_ref(" 第１２条 第２項 ")["表示"],
            "第12条第2項",
        )
        self.assertEqual(doc_tools.normalize_article_ref("第012条")["表示"], "第12条")

    # 形に合わない参照番号・0の番号・文字列でない値は ValueError になることを確かめる
    def test_article_ref_rejects_invalid(self):
        for bad in ["12条", "第1項", "第1条の2", "第0条", "第1条第0項", "第12条第", "", "第1条第2号"]:
            with self.assertRaises(ValueError, msg=bad):
                doc_tools.normalize_article_ref(bad)
        with self.assertRaises(ValueError):
            doc_tools.normalize_article_ref(12)

    # 期限の区分（期限切れ・本日・期限が近い）と、範囲外の除外が境界で正しいことを確かめる
    def test_deadlines_classify_at_boundaries(self):
        items = [
            ("消火器", "2026-12-13"),   # 1日前（期限切れ）
            ("換気扇", "2026-12-14"),   # 本日
            ("避難口", "2026-12-17"),   # 3日後（warn_days 以内）
            ("非常灯", "2026-12-18"),   # 4日後（warn_days の外）
        ]
        out = doc_tools.check_deadlines(items, "2026-12-14", 3)
        self.assertEqual(out["基準日"], "2026-12-14")
        self.assertEqual([w["名前"] for w in out["警告"]], ["消火器", "換気扇", "避難口"])
        self.assertEqual([w["区分"] for w in out["警告"]], ["期限切れ", "本日が期限", "期限が近い"])
        self.assertEqual([w["残り日数"] for w in out["警告"]], [-1, 0, 3])

    # 表示用の文字列が、区分と残り日数を含む形で組み立てられることを確かめる
    def test_deadlines_display_text(self):
        out = doc_tools.check_deadlines([("消火器", "2026-12-13")], "2026-12-14", 3)
        self.assertEqual(out["表示"], "消火器：期限 2026-12-13（期限切れ・1日超過）")

    # 警告の無い時は、警告の無い旨の文字列と空の一覧になることを確かめる
    def test_deadlines_none_warned(self):
        out = doc_tools.check_deadlines([("非常灯", "2027-06-01")], "2026-12-14", 30)
        self.assertEqual(out["警告"], [])
        self.assertEqual(out["表示"], "期限の警告はありません")

    # 残り日数の少ない順に並ぶことを確かめる（同じ日数の時は名前順）
    def test_deadlines_sorted(self):
        items = [("b", "2026-12-16"), ("a", "2026-12-16"), ("c", "2026-12-15")]
        out = doc_tools.check_deadlines(items, "2026-12-14", 5)
        self.assertEqual([w["名前"] for w in out["警告"]], ["c", "a", "b"])

    # date の値と YYYY-MM-DD の文字列を同じに扱うことを確かめる
    def test_deadlines_accept_date_objects(self):
        out = doc_tools.check_deadlines(
            [("点検", datetime.date(2026, 12, 15))],
            datetime.date(2026, 12, 14),
            1,
        )
        self.assertEqual(out["警告"][0]["区分"], "期限が近い")
        self.assertEqual(out["基準日"], "2026-12-14")

    # 不正な日付・不正な warn_days・不正な items は ValueError になることを確かめる
    def test_deadlines_reject_invalid_inputs(self):
        ok = [("点検", "2026-12-20")]
        with self.assertRaises(ValueError):
            doc_tools.check_deadlines(ok, "2026-02-30", 3)
        with self.assertRaises(ValueError):
            doc_tools.check_deadlines(ok, "2026/12/14", 3)
        with self.assertRaises(ValueError):
            doc_tools.check_deadlines(ok, datetime.datetime(2026, 12, 14, 9, 0), 3)
        with self.assertRaises(ValueError):
            doc_tools.check_deadlines(ok, "2026-12-14", True)
        with self.assertRaises(ValueError):
            doc_tools.check_deadlines(ok, "2026-12-14", -1)
        with self.assertRaises(ValueError):
            doc_tools.check_deadlines([("", "2026-12-20")], "2026-12-14", 3)
        with self.assertRaises(ValueError):
            doc_tools.check_deadlines([("点検",)], "2026-12-14", 3)
        with self.assertRaises(ValueError):
            doc_tools.check_deadlines("点検", "2026-12-14", 3)


if __name__ == "__main__":
    unittest.main()
