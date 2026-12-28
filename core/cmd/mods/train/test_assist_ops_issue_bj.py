# GGUF ヘッダ操作（assist_ops_issue_bj）の試験。OPS の登録、正常系、欠落・不正な入力の拒否を確かめる（Issue #62）
# {"責務":"run_gguf_header と OPS の対応を標準ライブラリの unittest で確かめる",
#  "処理":["OPS の登録を確かめる","正しい 16 進の結果を確かめる","欠落・型・16 進の誤りを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import struct
import unittest

import assist_ops_issue_bj


def header_hex(version=3, tensors=5, metadata=7):
    # 試験用の正しいヘッダを 16 進文字列にする
    raw = b"GGUF" + struct.pack("<I", version) + struct.pack("<Q", tensors) + struct.pack("<Q", metadata)
    return raw.hex()


class OpsRegistryTest(unittest.TestCase):
    # {"責務":"OPS の登録を確かめる","処理":["操作名と関数の対応を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_ops_maps_name_to_function(self):
        # 操作名 utility_gguf_header が run_gguf_header に対応する
        self.assertIs(assist_ops_issue_bj.OPS["utility_gguf_header"], assist_ops_issue_bj.run_gguf_header)


class RunGgufHeaderValidTest(unittest.TestCase):
    # {"責務":"正しい入力で結果が header に入ることを確かめる","処理":["正常なヘッダの結果を確かめる","問題のあるヘッダも例外なく結果になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_valid_header_returns_header_dict(self):
        # 正しいヘッダは header に検査結果が入る
        result = assist_ops_issue_bj.run_gguf_header({"data_hex": header_hex()})
        self.assertIn("header", result)
        self.assertTrue(result["header"]["magic_ok"])
        self.assertEqual(result["header"]["version"], 3)
        self.assertEqual(result["header"]["tensor_count"], 5)
        self.assertEqual(result["header"]["metadata_count"], 7)
        self.assertEqual(result["header"]["problems"], [])

    def test_bad_version_is_reported_not_raised(self):
        # 版が未対応でも例外にせず problems に入れる
        result = assist_ops_issue_bj.run_gguf_header({"data_hex": header_hex(version=9)})
        self.assertTrue(result["header"]["problems"])

    def test_uppercase_hex_is_accepted(self):
        # 大文字の 16 進も読める
        result = assist_ops_issue_bj.run_gguf_header({"data_hex": header_hex().upper()})
        self.assertTrue(result["header"]["magic_ok"])


class RunGgufHeaderErrorTest(unittest.TestCase):
    # {"責務":"不正な入力の拒否を確かめる","処理":["params の型の誤りを TypeError にすることを確かめる","欠落・型・16 進の誤りを ValueError にすることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_non_dict_params_raise_type_error(self):
        # dict 以外は TypeError
        with self.assertRaises(TypeError):
            assist_ops_issue_bj.run_gguf_header([header_hex()])

    def test_missing_data_hex_raises_value_error(self):
        # data_hex が無ければ ValueError
        with self.assertRaises(ValueError):
            assist_ops_issue_bj.run_gguf_header({})

    def test_non_string_data_hex_raises_value_error(self):
        # 文字列でない値は ValueError
        with self.assertRaises(ValueError):
            assist_ops_issue_bj.run_gguf_header({"data_hex": 1234})

    def test_invalid_hex_raises_value_error(self):
        # 16 進として読めない文字は ValueError（日本語）
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_bj.run_gguf_header({"data_hex": "zz"})
        self.assertIn("16 進", str(ctx.exception))

    def test_odd_length_hex_raises_value_error(self):
        # 桁数が奇数の 16 進は ValueError
        with self.assertRaises(ValueError):
            assist_ops_issue_bj.run_gguf_header({"data_hex": "4"})


if __name__ == "__main__":
    unittest.main()
