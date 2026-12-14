# 文字コードの復号（U1912）の試験。UTF-8、UTF-8 BOM、CP932 の日本語、空のデータ、どちらでもないバイト列の拒否、bytes 以外の拒否を確かめる。
# {"責務":{"module":"decode_text の正しい復号と、拒否すべき入力での例外を確かめる"},
#  "副作用":{"ファイル":"なし（試験の中で一時ファイルは作らない）"},"エラー":{"なし":"試験が失敗した時のみ unittest が報告する"}}
import unittest

from text_decode import decode_text


# decode_text の試験。入力データごとに、復号結果と文字コード名、拒否の例外を確かめる。
# {"責務":{"DecodeTextTest":"decode_text の正常系と異常系を検査する"},
#  "処理":["各テストで入力バイト列を作り、decode_text の戻り値または例外を比べる"],
#  "副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時（unittest が報告する）"}}
class DecodeTextTest(unittest.TestCase):
    # UTF-8 の日本語が utf-8 として読めることを確かめる。
    def test_utf8_japanese(self):
        text = "日本語の文章です。"
        self.assertEqual(decode_text(text.encode("utf-8")), (text, "utf-8"))

    # UTF-8 の BOM 付きは、BOM を除いた文字列が utf-8 として返ることを確かめる。
    def test_utf8_with_bom_strips_bom(self):
        text = "先頭に BOM があります。"
        data = b"\xef\xbb\xbf" + text.encode("utf-8")
        self.assertEqual(decode_text(data), (text, "utf-8"))

    # CP932（Shift_JIS 系）の日本語が cp932 として読めることを確かめる。
    def test_cp932_japanese(self):
        text = "旧来の文書です。ＡＢＣ"
        data = text.encode("cp932")
        # UTF-8 として不正なバイト列であることを前提にする
        with self.assertRaises(UnicodeDecodeError):
            data.decode("utf-8")
        self.assertEqual(decode_text(data), (text, "cp932"))

    # 空のデータは、UTF-8 として空文字列になることを確かめる。
    def test_empty_bytes(self):
        self.assertEqual(decode_text(b""), ("", "utf-8"))

    # UTF-8 でも CP932 でも読めないバイト列は ValueError になることを確かめる。
    def test_undecodable_bytes_rejected(self):
        # 0x81 は UTF-8 の先頭バイトとして不正で、CP932 では後続バイトが無いため不正
        with self.assertRaises(ValueError):
            decode_text(b"\x81")
        # 0xF0 は UTF-8 では4バイト列の先頭で後続が無く、CP932 では割り当てのない先頭バイト
        with self.assertRaises(ValueError):
            decode_text(b"\xf0")

    # bytes 以外（str、bytearray）は TypeError になることを確かめる。
    def test_non_bytes_rejected(self):
        for bad in ("日本語", bytearray(b"abc"), None, 123):
            with self.subTest(value=type(bad).__name__):
                with self.assertRaises(TypeError):
                    decode_text(bad)


if __name__ == "__main__":
    unittest.main()
