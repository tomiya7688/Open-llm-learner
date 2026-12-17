# neo_cli_args の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest
from unittest import mock

import neo_cli_args
from neo_cli_args import parse
from neo_config_io import normalize


# {"責務":{"ParseTest":"parse の引数読み取りと不正・空の入力を確かめる"},
#  "処理":["与えられた引数だけが辞書に入り、型が変換されることを確かめる","不正な引数が ValueError になり、型違いが TypeError になることを確かめる","normalize を通す時の呼び出しを確かめる"]}
class ParseTest(unittest.TestCase):
    # 正常: 与えた引数の値は結果に入り、残りは normalize の既定値になる
    def test_given_options_are_kept_and_defaults_filled(self):
        config = parse(["--tier", "gaming", "--cpu-count", "4"])
        self.assertEqual(config["tier"], "gaming")
        self.assertEqual(config["cpu_count"], 4)
        self.assertEqual(config, normalize({"tier": "gaming", "cpu_count": 4}))

    # 正常: 全てのオプションを読み取り、整数は int になる
    def test_reads_all_options(self):
        config = parse([
            "--tier", "dc", "--layers", "a,b", "--mode", "train",
            "--cpu-count", "8", "--checkpoint-every", "100", "--max-checkpoints", "3",
        ])
        self.assertEqual(config, normalize({
            "tier": "dc", "layers": "a,b", "mode": "train",
            "cpu_count": 8, "checkpoint_every": 100, "max_checkpoints": 3,
        }))

    # 正常: 引数が無ければ、normalize の既定値だけの辞書
    def test_no_arguments_gives_defaults(self):
        self.assertEqual(parse([]), normalize({}))

    # 正常: normalize が使える時は、読み取った辞書を通して結果にする
    def test_normalize_is_applied_when_available(self):
        fake = mock.Mock(return_value={"normalized": True})
        with mock.patch.object(neo_cli_args, "_normalize", fake):
            self.assertEqual(parse(["--tier", "gaming"]), {"normalized": True})
        fake.assert_called_once_with({"tier": "gaming"})

    # 不正: 未知の引数・値の欠落・整数でない値は ValueError（argparse の終了を含む）
    def test_invalid_arguments_raise_value_error(self):
        with self.assertRaises(ValueError):
            parse(["--unknown", "x"])
        with self.assertRaises(ValueError):
            parse(["--tier"])
        with self.assertRaises(ValueError):
            parse(["--cpu-count", "abc"])
        with self.assertRaises(ValueError):
            parse(["positional"])

    # 不正: 省略形（前方一致）は受け付けず ValueError
    def test_abbreviated_option_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse(["--tie", "gaming"])

    # 不正: 整数の引数が 0 以下、文字列の引数が空は ValueError
    def test_out_of_range_or_empty_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            parse(["--cpu-count", "0"])
        with self.assertRaises(ValueError):
            parse(["--checkpoint-every", "-1"])
        with self.assertRaises(ValueError):
            parse(["--max-checkpoints", "0"])
        with self.assertRaises(ValueError):
            parse(["--tier", ""])
        with self.assertRaises(ValueError):
            parse(["--layers", ""])

    # 不正: argv が list[str] でなければ TypeError
    def test_non_list_or_non_str_items_raise_type_error(self):
        with self.assertRaises(TypeError):
            parse("--tier gaming")
        with self.assertRaises(TypeError):
            parse(("--tier", "gaming"))
        with self.assertRaises(TypeError):
            parse(["--cpu-count", 4])


if __name__ == "__main__":
    unittest.main()
