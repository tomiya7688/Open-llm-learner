#!/usr/bin/env python3
# chat_attach_limits.check_attachment の試験（Z142）。上限ちょうどは許し、超過・許可外の種類・負の大きさは拒否することを確かめる。
# 確かめること:
#  (a) 上限ちょうど（5,000,000 バイト）の png は拒否されない
#  (b) 上限を 1 バイト超えると ValueError になる
#  (c) 許可外の種類（pdf・svg・空文字）は ValueError になる
#  (d) 負の大きさ・0・整数でない大きさは ValueError になる
#  (e) 許す 4 種類（png・jpeg・webp・gif）はいずれも通る
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chat_attach_limits import ALLOWED_MIME, MAX_ATTACH_BYTES, check_attachment  # noqa: E402


class TestCheckAttachment(unittest.TestCase):
    # {"責務":"上限ちょうどの大きさは許す（上限の境界）","処理":["上限と同じ大きさの png を検査する","例外が出ないことを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし"}
    def test_limit_exactly_ok(self):
        self.assertEqual(MAX_ATTACH_BYTES, 5_000_000)
        # 上限ちょうどは例外を出さずに通る
        check_attachment(MAX_ATTACH_BYTES, "image/png")

    # {"責務":"上限を超える大きさは拒否する","処理":["上限に 1 を足した大きさで検査する","ValueError になることを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし"}
    def test_over_limit_rejected(self):
        with self.assertRaises(ValueError):
            check_attachment(MAX_ATTACH_BYTES + 1, "image/png")

    # {"責務":"許可外の種類は拒否する","処理":["pdf・svg・空文字・大文字の別形式で検査する","いずれも ValueError になることを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし"}
    def test_disallowed_mime_rejected(self):
        for mime in ("application/pdf", "image/svg+xml", "", "IMAGE/PNG"):
            with self.subTest(mime=mime):
                with self.assertRaises(ValueError):
                    check_attachment(1000, mime)

    # {"責務":"負の大きさ・0・整数でない大きさは拒否する","処理":["負の数・0・小数・文字列・真偽値で検査する","いずれも ValueError になることを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし"}
    def test_bad_size_rejected(self):
        for size in (-1, -5000, 0, 1.5, "100", True):
            with self.subTest(size=size):
                with self.assertRaises(ValueError):
                    check_attachment(size, "image/png")

    # {"責務":"許す 4 種類はいずれも通す","処理":["許可一覧の各 MIME 型で 1000 バイトを検査する","例外が出ないことを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし"}
    def test_allowed_mimes_pass(self):
        self.assertEqual(ALLOWED_MIME, ("image/png", "image/jpeg", "image/webp", "image/gif"))
        for mime in ALLOWED_MIME:
            with self.subTest(mime=mime):
                check_attachment(1000, mime)


if __name__ == "__main__":
    unittest.main()
