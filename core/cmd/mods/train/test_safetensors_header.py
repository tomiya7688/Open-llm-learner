"""safetensors_header モジュールの試験です。標準ライブラリの unittest を使います。

試験の入力は、ここで小さな Safetensors のバイト列を組み立てて作ります。
"""

import json
import unittest

from safetensors_header import ALLOWED_DTYPES, parse_header


# {"責務":"テスト用の Safetensors のバイト列を組み立てる","処理":["ヘッダを JSON の bytes にする","先頭に 8 バイトのリトルエンディアン長を付ける","データ部を後ろにつなぐ"],"引数":{"header":"ヘッダの dict（そのまま JSON にする）または生の bytes","payload":"ヘッダの後ろに置くデータ部のbytes"},"戻り値":"Safetensors の形式の bytes","エラー":"なし"}
def build_bytes(header, payload=b""):
    # dict は JSON に直し、bytes はそのまま使います。
    if isinstance(header, dict):
        header_bytes = json.dumps(header).encode("utf-8")
    else:
        header_bytes = header
    return len(header_bytes).to_bytes(8, "little") + header_bytes + payload


class ParseHeaderValidTest(unittest.TestCase):
    """正しいヘッダを読めることを確認する試験です。"""

    def test_single_tensor_is_parsed(self):
        # 1 つのテンソルが名前・dtype・shape・範囲を持って返ることを確認します。
        data = build_bytes(
            {"w": {"dtype": "F32", "shape": [2, 2], "data_offsets": [0, 16]}},
            payload=b"\x00" * 16,
        )
        result = parse_header(data)
        self.assertEqual(result["count"], 1)
        self.assertEqual(
            result["tensors"][0],
            {"name": "w", "dtype": "F32", "shape": [2, 2], "start": 0, "end": 16},
        )

    def test_multiple_tensors_keep_order(self):
        # 複数のテンソルが、ヘッダに書かれた順序で並ぶことを確認します。
        data = build_bytes(
            {
                "a": {"dtype": "U8", "shape": [4], "data_offsets": [0, 4]},
                "b": {"dtype": "F16", "shape": [1], "data_offsets": [4, 6]},
            },
            payload=b"\x01" * 6,
        )
        result = parse_header(data)
        self.assertEqual(result["count"], 2)
        self.assertEqual([t["name"] for t in result["tensors"]], ["a", "b"])

    def test_metadata_key_is_skipped(self):
        # __metadata__ はテンソルとして数えられないことを確認します。
        data = build_bytes(
            {
                "__metadata__": {"format": "pt"},
                "w": {"dtype": "BOOL", "shape": [3], "data_offsets": [0, 3]},
            },
            payload=b"\x00" * 3,
        )
        result = parse_header(data)
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["tensors"][0]["name"], "w")

    def test_empty_object_gives_zero_tensors(self):
        # テンソルが無いヘッダ "{}" が件数 0 として読めることを確認します。
        result = parse_header(build_bytes(b"{}"))
        self.assertEqual(result, {"tensors": [], "count": 0})

    def test_trailing_payload_is_allowed(self):
        # ヘッダの範囲より後ろに余分なデータがあっても、検査に通ることを確認します。
        data = build_bytes(
            {"w": {"dtype": "I8", "shape": [1], "data_offsets": [0, 1]}},
            payload=b"\x05" * 100,
        )
        self.assertEqual(parse_header(data)["count"], 1)

    def test_scalar_shape_is_allowed(self):
        # 空の shape（スカラー）が通り、shape が空の配列のまま返ることを確認します。
        data = build_bytes(
            {"s": {"dtype": "F64", "shape": [], "data_offsets": [0, 8]}},
            payload=b"\x00" * 8,
        )
        self.assertEqual(parse_header(data)["tensors"][0]["shape"], [])

    def test_all_allowed_dtypes_are_accepted(self):
        # 対応する dtype がすべて受け入れられることを確認します。
        for dtype in ALLOWED_DTYPES:
            with self.subTest(dtype=dtype):
                data = build_bytes(
                    {"t": {"dtype": dtype, "shape": [0], "data_offsets": [0, 0]}}
                )
                self.assertEqual(parse_header(data)["tensors"][0]["dtype"], dtype)

    def test_bytearray_input_is_accepted(self):
        # bytes の代わりに bytearray を渡しても読めることを確認します。
        data = bytearray(build_bytes({"w": {"dtype": "U8", "shape": [1], "data_offsets": [0, 1]}}, b"\x00"))
        self.assertEqual(parse_header(data)["count"], 1)


class ParseHeaderErrorTest(unittest.TestCase):
    """誤ったヘッダを ValueError にすることを確認する試験です。"""

    def test_non_bytes_input_raises(self):
        # 文字列など bytes でない入力が ValueError になることを確認します。
        with self.assertRaises(ValueError):
            parse_header("not bytes")

    def test_short_input_raises(self):
        # 先頭 8 バイトに満たない入力が ValueError になることを確認します。
        with self.assertRaises(ValueError):
            parse_header(b"\x02\x00\x00")

    def test_header_size_below_minimum_raises(self):
        # ヘッダ長が 2 未満の時に ValueError になることを確認します。
        data = (1).to_bytes(8, "little") + b"{"
        with self.assertRaises(ValueError):
            parse_header(data)

    def test_data_shorter_than_header_raises(self):
        # ヘッダ長に対してバイト列が足りない時に ValueError になることを確認します。
        data = (50).to_bytes(8, "little") + b"{}"
        with self.assertRaises(ValueError):
            parse_header(data)

    def test_non_utf8_header_raises(self):
        # UTF-8 でないヘッダが ValueError になることを確認します。
        with self.assertRaises(ValueError):
            parse_header(build_bytes(b"\xff\xfe\xfd\xfc"))

    def test_invalid_json_raises(self):
        # JSON として読めないヘッダが ValueError になることを確認します。
        with self.assertRaises(ValueError):
            parse_header(build_bytes(b"{bad}"))

    def test_json_array_header_raises(self):
        # ヘッダの最上位が配列の時に ValueError になることを確認します。
        with self.assertRaises(ValueError):
            parse_header(build_bytes(b"[1, 2]"))

    def test_unknown_dtype_raises(self):
        # 対応していない dtype が ValueError になることを確認します。
        data = build_bytes(
            {"w": {"dtype": "F8", "shape": [1], "data_offsets": [0, 1]}}, b"\x00"
        )
        with self.assertRaises(ValueError):
            parse_header(data)

    def test_start_greater_than_end_raises(self):
        # 開始が終了より後ろの時に ValueError になることを確認します。
        data = build_bytes(
            {"w": {"dtype": "U8", "shape": [1], "data_offsets": [3, 1]}}, b"\x00" * 4
        )
        with self.assertRaises(ValueError):
            parse_header(data)

    def test_end_beyond_payload_raises(self):
        # 終了がデータ部の長さを超える時に ValueError になることを確認します。
        data = build_bytes(
            {"w": {"dtype": "U8", "shape": [4], "data_offsets": [0, 4]}}, b"\x00" * 2
        )
        with self.assertRaises(ValueError):
            parse_header(data)

    def test_negative_offset_raises(self):
        # 負の開始位置が ValueError になることを確認します。
        data = build_bytes(
            {"w": {"dtype": "U8", "shape": [1], "data_offsets": [-1, 1]}}, b"\x00"
        )
        with self.assertRaises(ValueError):
            parse_header(data)

    def test_string_offset_raises(self):
        # 文字列の位置が ValueError になることを確認します。
        data = build_bytes(
            {"w": {"dtype": "U8", "shape": [1], "data_offsets": ["0", 1]}}, b"\x00"
        )
        with self.assertRaises(ValueError):
            parse_header(data)

    def test_negative_shape_dimension_raises(self):
        # 負の次元を持つ shape が ValueError になることを確認します。
        data = build_bytes(
            {"w": {"dtype": "U8", "shape": [-2], "data_offsets": [0, 0]}}
        )
        with self.assertRaises(ValueError):
            parse_header(data)

    def test_missing_tensor_key_raises(self):
        # dtype などの項目が無いテンソル定義が ValueError になることを確認します。
        data = build_bytes({"w": {"dtype": "U8", "shape": [1]}}, b"\x00")
        with self.assertRaises(ValueError):
            parse_header(data)


if __name__ == "__main__":
    unittest.main()
