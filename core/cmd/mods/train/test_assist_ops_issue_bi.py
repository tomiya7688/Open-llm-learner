"""assist_ops_issue_bi モジュールの試験です。標準ライブラリの unittest を使います。

入力の 16 進数は、ここで小さな Safetensors のヘッダを組み立てて作ります。
"""

import json
import unittest

from assist_ops_issue_bi import OPS, run_safetensors_header


# {"責務":"テスト用の Safetensors のバイト列を 16 進数の文字列にする","処理":["ヘッダを JSON にする","8 バイトの長さとヘッダとデータ部をつなぐ","16 進数の文字列にする"],"引数":{"header":"ヘッダの dict","payload":"データ部のbytes"},"戻り値":"16 進数の文字列","エラー":"なし"}
def make_hex(header, payload=b""):
    header_bytes = json.dumps(header).encode("utf-8")
    data = len(header_bytes).to_bytes(8, "little") + header_bytes + payload
    return data.hex()


class RunSafetensorsHeaderTest(unittest.TestCase):
    """run_safetensors_header の戻り値と例外を確認する試験です。"""

    def test_ops_maps_name_to_function(self):
        # 操作名 utility_safetensors_header が run_safetensors_header に対応することを確認します。
        self.assertIs(OPS["utility_safetensors_header"], run_safetensors_header)
        self.assertEqual(set(OPS), {"utility_safetensors_header"})

    def test_valid_hex_returns_header(self):
        # 正しい 16 進数が header キーの下にテンソルの一覧を返すことを確認します。
        hex_text = make_hex(
            {"w": {"dtype": "F32", "shape": [2], "data_offsets": [0, 8]}}, b"\x00" * 8
        )
        result = run_safetensors_header({"data_hex": hex_text})
        self.assertEqual(result["header"]["count"], 1)
        self.assertEqual(result["header"]["tensors"][0]["name"], "w")

    def test_result_has_only_header_key(self):
        # 戻り値が header キーだけを持つことを確認します。
        hex_text = make_hex({})
        result = run_safetensors_header({"data_hex": hex_text})
        self.assertEqual(list(result), ["header"])

    def test_params_not_dict_raises_type_error(self):
        # params が dict でない時に TypeError になることを確認します。
        with self.assertRaises(TypeError):
            run_safetensors_header(["data_hex"])

    def test_missing_data_hex_raises_value_error(self):
        # data_hex が無い時に日本語の ValueError になることを確認します。
        with self.assertRaisesRegex(ValueError, "data_hex"):
            run_safetensors_header({})

    def test_non_string_data_hex_raises_value_error(self):
        # data_hex が文字列でない時に ValueError になることを確認します。
        with self.assertRaises(ValueError):
            run_safetensors_header({"data_hex": 12})

    def test_odd_length_hex_raises_value_error(self):
        # 桁数が奇数の 16 進数が ValueError になることを確認します。
        with self.assertRaisesRegex(ValueError, "16 進数"):
            run_safetensors_header({"data_hex": "abc"})

    def test_invalid_header_propagates_value_error(self):
        # 16 進数は正しくても、ヘッダが誤っていれば ValueError になることを確認します。
        with self.assertRaises(ValueError):
            run_safetensors_header({"data_hex": "00"})


if __name__ == "__main__":
    unittest.main()
