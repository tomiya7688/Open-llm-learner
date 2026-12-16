# 利用者向けの手順（docs/design/user-cli-guide.md）のコマンド例を、hf_cli_args.parse_args に通す試験（V4119）。通信はしない。
import shlex
import unittest

import hf_cli_args as ha

# user-cli-guide.md の例と同じ引数（コマンド名と python3 の行は除く）。トークンは説明用の偽の値。
DUMMY_TOKEN = "dummy-value"


# {"責務":{"HfCliUsageExamplesTest":"利用者向けの手順の例が、書かれた通りの解析結果になることを確かめる"}}
class HfCliUsageExamplesTest(unittest.TestCase):
    # {"責務":{"_argv_from_example":"手順の例のコマンド文字列から、hf_cli_args.py の後ろの引数を取り出す"},
    #  "処理":["shlex で分けて、hf_cli_args.py の要素の後ろを返す"],"引数":{"line":"手順のコマンド文字列"},"戻り値":{"argv":"引数の list"}}
    def _argv_from_example(self, line):
        tokens = shlex.split(line)
        index = next(i for i, tok in enumerate(tokens) if tok.endswith("hf_cli_args.py"))
        return tokens[index + 1:]

    # {"責務":{"test_first_example_reads_defaults":"--repo だけの例で revision と out_dir の既定値が入り、トークンなしになることを確かめる"},
    #  "処理":["python3 ... --repo org/model の引数を parse_args に通す","手順の出力（main・revision=main・out_dir=hf_out・token_set=False）と同じ値か確かめる"],"引数":{},"戻り値":[]}
    def test_first_example_reads_defaults(self):
        argv = self._argv_from_example("python3 core/cmd/mods/train/hf_cli_args.py --repo org/model")
        result = ha.parse_args(argv, {})
        self.assertEqual(result, {"repo": "org/model", "revision": "main", "out_dir": "hf_out", "token_set": False})

    # {"責務":{"test_second_example_equal_form":"--name=値 の形の例が、出力先 out1 を読むことを確かめる"},
    #  "処理":["--repo=org/model --out-dir=out1 を parse_args に通し、out_dir が out1 になるか確かめる"],"引数":{},"戻り値":[]}
    def test_second_example_equal_form(self):
        argv = self._argv_from_example("python3 core/cmd/mods/train/hf_cli_args.py --repo=org/model --out-dir=out1")
        result = ha.parse_args(argv, {})
        self.assertEqual(result["repo"], "org/model")
        self.assertEqual(result["revision"], "main")
        self.assertEqual(result["out_dir"], "out1")
        self.assertFalse(result["token_set"])

    # {"責務":{"test_token_example_sets_flag_without_value":"HF_TOKEN を付けた例が token_set を True にし、値を結果に含めないことを確かめる"},
    #  "処理":["HF_TOKEN=dummy-value の例を、環境の対応として渡す","token_set が True で、結果に dummy-value が含まれないか確かめる"],"引数":{},"戻り値":[]}
    def test_token_example_sets_flag_without_value(self):
        line = "HF_TOKEN=dummy-value python3 core/cmd/mods/train/hf_cli_args.py --repo org/model"
        # 行頭の環境変数の代入を環境の対応として読む
        assignment, _, command = line.partition(" ")
        key, _, value = assignment.partition("=")
        argv = self._argv_from_example(command)
        result = ha.parse_args(argv, {key: value})
        self.assertTrue(result["token_set"])
        self.assertEqual(result["repo"], "org/model")
        self.assertNotIn(DUMMY_TOKEN, repr(result))

    # {"責務":{"test_error_examples_raise":"手順の誤りの例が、説明された誤りの文で ValueError になることを確かめる"},
    #  "処理":["--repo がない例で「--repo は必須です」","--token x の例と --help の例で「不明な引数です」の文になるか確かめる"],"引数":{},"戻り値":[]}
    def test_error_examples_raise(self):
        with self.assertRaises(ValueError) as ctx:
            ha.parse_args(self._argv_from_example("python3 core/cmd/mods/train/hf_cli_args.py"), {})
        self.assertEqual(str(ctx.exception), "--repo は必須です")
        for line in (
            "python3 core/cmd/mods/train/hf_cli_args.py --repo org/model --token x",
            "python3 core/cmd/mods/train/hf_cli_args.py --help",
        ):
            with self.subTest(line=line):
                with self.assertRaises(ValueError) as ctx:
                    ha.parse_args(self._argv_from_example(line), {})
                self.assertEqual(
                    str(ctx.exception),
                    "不明な引数です（--repo・--revision・--out-dir のみ指定できます）",
                )


if __name__ == "__main__":
    unittest.main()
