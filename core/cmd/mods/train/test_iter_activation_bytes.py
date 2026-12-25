"""iter_activation_bytes.py の単体試験です。"""

import unittest

import iter_activation_bytes


# {"責務":"iter_activation_bytes の型ごとのバイト数と見積もりの検査を検証する","処理":["型名ごとの1要素のバイト数を確かめる","既知の数値で重み・活性化・合計を確かめる","型と範囲の誤りで例外が出ることを確かめる"],"引数":{},"戻り値":"なし（unittest の結果で判定）","エラー":"検証に失敗した場合は unittest が失敗として報告する"}
class IterActivationBytesTest(unittest.TestCase):
    # {"責務":"fp32 の1要素が4バイトであることを確かめる","処理":["activation_bytes('fp32') を求める","4 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_fp32_is_four_bytes(self):
        self.assertEqual(iter_activation_bytes.activation_bytes("fp32"), 4)

    # {"責務":"fp16 と bf16 の1要素が2バイトであることを確かめる","処理":["両方の型のバイト数を求める","どちらも 2 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_fp16_and_bf16_are_two_bytes(self):
        self.assertEqual(iter_activation_bytes.activation_bytes("fp16"), 2)
        self.assertEqual(iter_activation_bytes.activation_bytes("bf16"), 2)

    # {"責務":"int8 の1要素が1バイトであることを確かめる","処理":["activation_bytes('int8') を求める","1 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_int8_is_one_byte(self):
        self.assertEqual(iter_activation_bytes.activation_bytes("int8"), 1)

    # {"責務":"対応しない型名を拒否することを確かめる","処理":["fp64 と空文字で求める","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_unknown_dtype_raises_value_error(self):
        with self.assertRaises(ValueError):
            iter_activation_bytes.activation_bytes("fp64")
        with self.assertRaises(ValueError):
            iter_activation_bytes.activation_bytes("")

    # {"責務":"文字列でない型指定を拒否することを確かめる","処理":["None・整数・リストで求める","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_non_string_dtype_raises_value_error(self):
        for bad in (None, 4, ["fp16"]):
            with self.assertRaises(ValueError):
                iter_activation_bytes.activation_bytes(bad)

    # {"責務":"fp32 指定の見積もりが既定の式と一致することを確かめる","処理":["重み 1,000 と活性化 500 を fp32 で見積もる","重み 4,000・活性化 2,000・合計 6,000 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_fp32_estimate_matches_default_formula(self):
        got = iter_activation_bytes.estimate_with_dtype(1000, 500, "fp32")
        self.assertEqual(got, {"weights": 4000, "activations": 2000, "total": 6000})

    # {"責務":"fp16 指定では活性化だけが半分になることを確かめる","処理":["同じ要素数を fp16 で見積もる","活性化が 1,000 になり、重みは 4,000 のままであることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_fp16_halves_activations_only(self):
        got = iter_activation_bytes.estimate_with_dtype(1000, 500, "fp16")
        self.assertEqual(got["weights"], 4000)
        self.assertEqual(got["activations"], 1000)
        self.assertEqual(got["total"], 5000)

    # {"責務":"int8 指定では活性化が1バイトずつになることを確かめる","処理":["同じ要素数を int8 で見積もる","活性化が 500 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_int8_uses_one_byte_per_activation(self):
        got = iter_activation_bytes.estimate_with_dtype(1000, 500, "int8")
        self.assertEqual(got["activations"], 500)

    # {"責務":"0 を含む入力で各値が0になることを確かめる","処理":["パラメータ数と要素数を 0 にして見積もる","すべて 0 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_zero_inputs_give_zero_totals(self):
        got = iter_activation_bytes.estimate_with_dtype(0, 0, "bf16")
        self.assertEqual(got, {"weights": 0, "activations": 0, "total": 0})

    # {"責務":"合計が重みと活性化の和になることを確かめる","処理":["任意の値で見積もる","total が weights と activations の和に一致することを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_total_is_sum_of_parts(self):
        got = iter_activation_bytes.estimate_with_dtype(123, 457, "fp16")
        self.assertEqual(got["total"], got["weights"] + got["activations"])

    # {"責務":"負の値とbool・float を拒否することを確かめる","処理":["負の値・True・1.5 を渡して見積もる","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_invalid_counts_raise_value_error(self):
        with self.assertRaises(ValueError):
            iter_activation_bytes.estimate_with_dtype(-1, 10, "fp32")
        with self.assertRaises(ValueError):
            iter_activation_bytes.estimate_with_dtype(10, True, "fp32")
        with self.assertRaises(ValueError):
            iter_activation_bytes.estimate_with_dtype(10, 1.5, "fp32")

    # {"責務":"見積もりでも対応しない型を拒否することを確かめる","処理":["fp64 で見積もる","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_estimate_rejects_unknown_dtype(self):
        with self.assertRaises(ValueError):
            iter_activation_bytes.estimate_with_dtype(10, 10, "fp64")


if __name__ == "__main__":
    unittest.main()
