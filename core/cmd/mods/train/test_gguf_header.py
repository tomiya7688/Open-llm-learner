# GGUF ヘッダ検査（gguf_header.check_header）の試験。マジック、版、件数、短い入力、型の誤りを確かめる（Issue #62）
# {"責務":"check_header の判定を標準ライブラリの unittest で確かめる",
#  "処理":["正しいヘッダの判定を確かめる","マジック・版・件数の誤りを確かめる","短い入力と型の誤りを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import struct
import unittest

import gguf_header


def make_header(magic=b"GGUF", version=3, tensors=1, metadata=2, extra=b""):
    # 試験用のヘッダを組み立てる。各項目を差し替えられるようにする
    return magic + struct.pack("<I", version) + struct.pack("<Q", tensors) + struct.pack("<Q", metadata) + extra


class CheckHeaderValidTest(unittest.TestCase):
    # {"責務":"正しいヘッダを受けた時の結果を確かめる","処理":["版 2 と 3 の通過を確かめる","件数の読み取りを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_version_three_is_accepted(self):
        # 版 3 は問題なし
        result = gguf_header.check_header(make_header(version=3))
        self.assertTrue(result["magic_ok"])
        self.assertEqual(result["version"], 3)
        self.assertEqual(result["problems"], [])

    def test_version_two_is_accepted(self):
        # 版 2 も問題なし
        result = gguf_header.check_header(make_header(version=2))
        self.assertEqual(result["version"], 2)
        self.assertEqual(result["problems"], [])

    def test_counts_are_read_as_little_endian_uint64(self):
        # テンソル件数と metadata 件数を読む
        result = gguf_header.check_header(make_header(tensors=291, metadata=24))
        self.assertEqual(result["tensor_count"], 291)
        self.assertEqual(result["metadata_count"], 24)

    def test_trailing_bytes_are_ignored(self):
        # ヘッダの後ろに続く内容は検査の対象外
        result = gguf_header.check_header(make_header(extra=b"\x00" * 100))
        self.assertEqual(result["problems"], [])

    def test_zero_counts_are_valid(self):
        # 件数 0 は正しい
        result = gguf_header.check_header(make_header(tensors=0, metadata=0))
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["tensor_count"], 0)


class CheckHeaderProblemTest(unittest.TestCase):
    # {"責務":"誤ったヘッダで問題が報告されることを確かめる","処理":["マジックの誤りを確かめる","版の誤りを確かめる","件数の上限超えを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_wrong_magic_is_reported(self):
        # マジックが違えば magic_ok は False で問題が出る
        result = gguf_header.check_header(make_header(magic=b"GGML"))
        self.assertFalse(result["magic_ok"])
        self.assertTrue(any("マジック" in p for p in result["problems"]))

    def test_version_one_is_rejected(self):
        # 版 1 は未対応
        result = gguf_header.check_header(make_header(version=1))
        self.assertEqual(result["version"], 1)
        self.assertTrue(any("版" in p for p in result["problems"]))

    def test_version_four_is_rejected(self):
        # 版 4 は未対応
        result = gguf_header.check_header(make_header(version=4))
        self.assertTrue(any("版" in p for p in result["problems"]))

    def test_tensor_count_over_limit_is_reported(self):
        # テンソル件数が上限を超えたら問題になり、読んだ値は残す
        result = gguf_header.check_header(make_header(tensors=1_000_001))
        self.assertEqual(result["tensor_count"], 1_000_001)
        self.assertTrue(any("テンソル件数" in p for p in result["problems"]))

    def test_metadata_count_over_limit_is_reported(self):
        # metadata 件数が上限を超えたら問題になる
        result = gguf_header.check_header(make_header(metadata=2_000_000))
        self.assertTrue(any("metadata 件数" in p for p in result["problems"]))

    def test_count_at_limit_is_valid(self):
        # 上限ちょうどは問題なし
        result = gguf_header.check_header(make_header(tensors=1_000_000, metadata=1_000_000))
        self.assertEqual(result["problems"], [])

    def test_multiple_problems_are_all_listed(self):
        # 複数の問題は一度に全部並ぶ
        result = gguf_header.check_header(make_header(magic=b"XXXX", version=9))
        self.assertFalse(result["magic_ok"])
        self.assertGreaterEqual(len(result["problems"]), 2)


class CheckHeaderShortInputTest(unittest.TestCase):
    # {"責務":"短い入力と空の入力の扱いを確かめる","処理":["空入力で問題になり、件数が 0 であることを確かめる","24 バイト未満で件数が 0 のままであることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_empty_bytes_give_problems_and_zero_counts(self):
        # 空の入力は長さの問題になり、件数は 0
        result = gguf_header.check_header(b"")
        self.assertFalse(result["magic_ok"])
        self.assertEqual(result["tensor_count"], 0)
        self.assertEqual(result["metadata_count"], 0)
        self.assertTrue(any("24 バイト未満" in p for p in result["problems"]))

    def test_short_buffer_keeps_counts_at_zero(self):
        # 23 バイトしかなければ件数は読まず 0 のまま
        data = make_header()[:23]
        result = gguf_header.check_header(data)
        self.assertEqual(result["tensor_count"], 0)
        self.assertEqual(result["metadata_count"], 0)
        self.assertTrue(any("24 バイト未満" in p for p in result["problems"]))

    def test_short_buffer_still_reports_magic(self):
        # 短くてもマジックが読めれば照合する
        result = gguf_header.check_header(b"GGUF")
        self.assertTrue(result["magic_ok"])
        self.assertEqual(result["version"], 0)


class CheckHeaderTypeTest(unittest.TestCase):
    # {"責務":"bytes 以外の入力を ValueError で拒否することを確かめる","処理":["str・int・None の拒否を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_str_is_rejected_with_value_error(self):
        # 文字列は bytes ではないので ValueError
        with self.assertRaises(ValueError):
            gguf_header.check_header("GGUF")

    def test_none_is_rejected_with_value_error(self):
        # None は受けない
        with self.assertRaises(ValueError):
            gguf_header.check_header(None)


if __name__ == "__main__":
    unittest.main()
