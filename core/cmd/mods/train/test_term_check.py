# 表記の統一（禁止語の検査）の試験。一致の位置、大文字小文字、重なり、空の text、不正な pairs の拒否、一致なしを確かめる。
# {"責務":{"module":"term_check.find_terms の動作を標準の unittest で確かめる"},
#  "処理":["一致の位置と推奨語を確かめる","大文字小文字を区別しないことを確かめる","重なる一致を両方返すことを確かめる","空の text と一致なしを確かめる","不正な pairs を ValueError で拒否することを確かめる"]}
import unittest

import term_check


# term_check.find_terms の試験をまとめるクラス。
#
# {"責務":{"class":"find_terms の仕様を試験する"},
#  "処理":["位置・推奨語・並び順を確かめる","入力の検査（ValueError）を確かめる"]}
class TermCheckTest(unittest.TestCase):

    # 一致の開始と終了の位置、禁止語と推奨語が正しく返ることを確かめる。
    #
    # {"責務":{"test":"一致の位置を確かめる"},
    #  "処理":["本文の中に一つの禁止語を置く","開始・終了・推奨語を比べる","同じ禁止語が二回あれば二回返ることを確かめる"]}
    def test_position_and_prefer(self):
        pairs = [{"ban": "見れる", "prefer": "見られる"}]
        # 「見れる」は本文の 2 文字目から 3 文字分ある
        got = term_check.find_terms("ここで見れる", pairs)
        self.assertEqual(got, [{"start": 3, "end": 6, "ban": "見れる", "prefer": "見られる"}])
        # 二回出現する場合は二つとも返る
        got = term_check.find_terms("見れると見れる", pairs)
        self.assertEqual([(g["start"], g["end"]) for g in got], [(0, 3), (4, 7)])

    # 大文字小文字を区別せず一致することを確かめる。
    #
    # {"責務":{"test":"大文字小文字を区別しないことを確かめる"},
    #  "処理":["英字の禁止語を大文字・小文字の違う本文と比べる","位置は本文の元の表記に対して返ることを確かめる"]}
    def test_case_insensitive(self):
        pairs = [{"ban": "Colour", "prefer": "color"}]
        got = term_check.find_terms("The COLOUR and colour", pairs)
        self.assertEqual([(g["start"], g["end"]) for g in got], [(4, 10), (15, 21)])
        self.assertEqual(got[0]["ban"], "Colour")
        self.assertEqual(got[0]["prefer"], "color")

    # 重なる一致を両方返すことを確かめる（同じ禁止語どうし、異なる禁止語どうしの両方）。
    #
    # {"責務":{"test":"重なる一致を取りこぼさないことを確かめる"},
    #  "処理":["同じ禁止語が重なる本文で全ての開始位置が返ることを確かめる","異なる禁止語が重なる時に両方返ることを確かめる","結果が開始位置の昇順になることを確かめる"]}
    def test_overlap(self):
        # 「aa」は「aaaa」の中で 0・1・2 から始まり、重なって三回ある
        got = term_check.find_terms("aaaa", [{"ban": "aa", "prefer": "a"}])
        self.assertEqual([(g["start"], g["end"]) for g in got], [(0, 2), (1, 3), (2, 4)])
        # 「ABC」と「BCD」は「ABCD」の中で 1 文字目から重なる。両方返る
        pairs = [{"ban": "ABC", "prefer": "x"}, {"ban": "BCD", "prefer": "y"}]
        got = term_check.find_terms("ABCD", pairs)
        self.assertEqual([(g["ban"], g["start"], g["end"]) for g in got], [("ABC", 0, 3), ("BCD", 1, 4)])
        # 禁止語が推奨語を含む場合も、両方の範囲を返す
        pairs = [{"ban": "見れ", "prefer": "見ら"}, {"ban": "見れる", "prefer": "見られる"}]
        got = term_check.find_terms("見れる", pairs)
        self.assertEqual([(g["start"], g["end"]) for g in got], [(0, 2), (0, 3)])

    # 空の本文は空の一覧になることを確かめる。
    #
    # {"責務":{"test":"空の text を確かめる"},
    #  "処理":["空文字列を検査する","空の一覧が返ることを確かめる"]}
    def test_empty_text(self):
        self.assertEqual(term_check.find_terms("", [{"ban": "見れる", "prefer": "見られる"}]), [])

    # 一致が無い時は空の一覧になることを確かめる。
    #
    # {"責務":{"test":"一致なしを確かめる"},
    #  "処理":["禁止語が本文に無い時は空の一覧を返すことを確かめる","部分一致だけの本文も空になることを確かめる"]}
    def test_no_match(self):
        pairs = [{"ban": "見れる", "prefer": "見られる"}]
        self.assertEqual(term_check.find_terms("食べられる", pairs), [])
        self.assertEqual(term_check.find_terms("見ら", pairs), [])

    # 不正な入力（text・pairs・各要素）が ValueError で拒否されることを確かめる。
    #
    # {"責務":{"test":"入力の検査を確かめる"},
    #  "処理":["text が文字列でない時を拒否する","pairs が空・リスト以外の時を拒否する","要素が辞書でない時を拒否する","ban・prefer が空・文字列以外の時を拒否する"]}
    def test_invalid_inputs_rejected(self):
        ok = [{"ban": "見れる", "prefer": "見られる"}]
        # text が文字列でない
        with self.assertRaises(ValueError):
            term_check.find_terms(None, ok)
        with self.assertRaises(ValueError):
            term_check.find_terms(b"bytes", ok)
        # pairs が空、またはリストでない
        with self.assertRaises(ValueError):
            term_check.find_terms("text", [])
        with self.assertRaises(ValueError):
            term_check.find_terms("text", None)
        with self.assertRaises(ValueError):
            term_check.find_terms("text", "見れる")
        # 要素が辞書でない
        with self.assertRaises(ValueError):
            term_check.find_terms("text", ["見れる"])
        # ban・prefer が無い、空、文字列でない
        with self.assertRaises(ValueError):
            term_check.find_terms("text", [{"ban": "見れる"}])
        with self.assertRaises(ValueError):
            term_check.find_terms("text", [{"ban": "", "prefer": "見られる"}])
        with self.assertRaises(ValueError):
            term_check.find_terms("text", [{"ban": "見れる", "prefer": ""}])
        with self.assertRaises(ValueError):
            term_check.find_terms("text", [{"ban": 1, "prefer": "見られる"}])


if __name__ == "__main__":
    unittest.main()
