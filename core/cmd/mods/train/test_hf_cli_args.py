# Hugging Face 取得の CLI の引数の読み取り（hf_cli_args.py・U3724）の試験。
import unittest

import hf_cli_args as ha

_SECRET = "hf_TESTSECRET_value_12345"


# {"責務":{"HfCliArgsTest":"必須の repo・既定値・フラグの形・トークンの扱いと不正な入力の拒否を確かめる"}}
class HfCliArgsTest(unittest.TestCase):
    # {"責務":{"test_repo_required_and_defaults":"repo が必須で、revision と out_dir に既定値が入ることを確かめる"},
    #  "処理":["repo のみ指定した時に main と hf_out が入るか、repo がない時に ValueError になるか確かめる"],"引数":{},"戻り値":[]}
    def test_repo_required_and_defaults(self):
        result = ha.parse_args(["--repo", "org/model-1.0"], {})
        self.assertEqual(result["repo"], "org/model-1.0")
        self.assertEqual(result["revision"], "main")
        self.assertEqual(result["out_dir"], "hf_out")
        self.assertFalse(result["token_set"])
        with self.assertRaises(ValueError):
            ha.parse_args([], {})

    # {"責務":{"test_flags_both_forms":"--name value と --name=value の両方の形を読めることを確かめる"},
    #  "処理":["空白区切りと = 区切りで同じ結果になるか確かめる"],"引数":{},"戻り値":[]}
    def test_flags_both_forms(self):
        spaced = ha.parse_args(["--repo", "a/b", "--revision", "v2", "--out-dir", "out"], {})
        joined = ha.parse_args(["--repo=a/b", "--revision=v2", "--out-dir=out"], {})
        self.assertEqual(spaced, joined)
        self.assertEqual(spaced["revision"], "v2")
        self.assertEqual(spaced["out_dir"], "out")

    # {"責務":{"test_repo_pattern":"repo の形（組織名/モデル名）を確かめることを確かめる"},
    #  "処理":["形が合う名前は通り、区切りのない・余分な / を含む・空白を含む名前は拒否されるか確かめる"],"引数":{},"戻り値":[]}
    def test_repo_pattern(self):
        self.assertEqual(ha.parse_args(["--repo", "Org_1.x/Model-2"], {})["repo"], "Org_1.x/Model-2")
        for bad in ("model", "a/b/c", "a b/c", "a/", "/b", "a/b;rm"):
            with self.assertRaises(ValueError, msg=bad):
                ha.parse_args(["--repo", bad], {})

    # {"責務":{"test_rejects_unknown_and_positional":"不明なフラグ・位置引数・値のないフラグを拒否することを確かめる"},
    #  "処理":["--token・未知のフラグ・位置引数・値の欠けた --repo で ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_rejects_unknown_and_positional(self):
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "a/b", "--verbose"], {})
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "a/b", "extra"], {})
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo"], {})
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "--revision", "main"], {})

    # {"責務":{"test_token_flag_rejected":"トークンをコマンドライン引数で渡すことを拒否することを確かめる"},
    #  "処理":["--token と --token=値 の両方で ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_token_flag_rejected(self):
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "a/b", "--token", _SECRET], {})
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "a/b", f"--token={_SECRET}"], {})

    # {"責務":{"test_error_does_not_echo_values":"エラー文に引数の値（トークンの値を含む）を出さないことを確かめる"},
    #  "処理":["不明な値を含む引数でエラー文を取り、トークンの値が入らないか確かめる"],"引数":{},"戻り値":[]}
    def test_error_does_not_echo_values(self):
        with self.assertRaises(ValueError) as ctx:
            ha.parse_args([_SECRET], {})
        self.assertNotIn(_SECRET, str(ctx.exception))

    # {"責務":{"test_duplicate_flag_rejected":"同じフラグの重複指定を拒否することを確かめる"},
    #  "処理":["--revision を二度指定して ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_duplicate_flag_rejected(self):
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "a/b", "--revision", "x", "--revision", "y"], {})

    # {"責務":{"test_revision_and_out_dir_validation":"空や空白を含む revision・空の out_dir を拒否することを確かめる"},
    #  "処理":["空の版、空白を含む版、先頭 - の版、空の出力先で ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_revision_and_out_dir_validation(self):
        for bad in ("", "a b", "-x"):
            with self.assertRaises(ValueError, msg=bad):
                ha.parse_args(["--repo", "a/b", "--revision", bad], {})
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "a/b", "--out-dir", ""], {})

    # {"責務":{"test_token_read_from_environ_only":"トークンは環境変数 HF_TOKEN からのみ読み、有無だけを返すことを確かめる"},
    #  "処理":["HF_TOKEN がある時 token_set が True、空白のみや未設定の時 False になるか確かめる"],"引数":{},"戻り値":[]}
    def test_token_read_from_environ_only(self):
        self.assertTrue(ha.parse_args(["--repo", "a/b"], {"HF_TOKEN": _SECRET})["token_set"])
        self.assertFalse(ha.parse_args(["--repo", "a/b"], {"HF_TOKEN": "   "})["token_set"])
        self.assertFalse(ha.parse_args(["--repo", "a/b"], {})["token_set"])
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "a/b"], {"HF_TOKEN": 123})

    # {"責務":{"test_token_absent_from_result_repr":"結果の repr と str に トークンの値が含まれないことを確かめる"},
    #  "処理":["トークンを設定して結果を作り、repr・str の両方に値が無いか確かめる"],"引数":{},"戻り値":[]}
    def test_token_absent_from_result_repr(self):
        result = ha.parse_args(["--repo", "a/b"], {"HF_TOKEN": _SECRET})
        self.assertNotIn(_SECRET, repr(result))
        self.assertNotIn(_SECRET, str(result))
        self.assertNotIn(_SECRET, repr(result.values()))

    # {"責務":{"test_rejects_bad_environ_and_argv_types":"環境の型と引数の型が不正な時に拒否することを確かめる"},
    #  "処理":["environ に list を与え、argv に数値を含めて ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_rejects_bad_environ_and_argv_types(self):
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", "a/b"], ["HF_TOKEN"])
        with self.assertRaises(ValueError):
            ha.parse_args(["--repo", 3], {})
        with self.assertRaises(ValueError):
            ha.parse_args("--repo a/b", {})


# {"責務":{"HfCliMainTest":"main が repo・revision・out_dir・token_set の四行だけを出し、トークンの値と通信を出さないことを確かめる"}}
class HfCliMainTest(unittest.TestCase):
    # {"責務":{"test_prints_four_lines_without_token":"成功時は四行だけを出し、トークンの値が無く、urlopen を呼ばないことを確かめる"},
    #  "処理":["HF_TOKEN を設定して main を呼び、標準出力を集める","四行の形と token_set=True を確かめる","urlopen が呼ばれないことを確かめる"],"引数":{},"戻り値":[]}
    def test_prints_four_lines_without_token(self):
        import contextlib
        import io
        from unittest import mock
        buf = io.StringIO()
        with mock.patch("urllib.request.urlopen") as net, contextlib.redirect_stdout(buf):
            code = ha.main(["--repo", "a/b"], {"HF_TOKEN": _SECRET})
        self.assertEqual(code, 0)
        self.assertFalse(net.called)
        lines = buf.getvalue().splitlines()
        self.assertEqual(lines, ["repo=a/b", "revision=main", "out_dir=hf_out", "token_set=True"])
        self.assertNotIn(_SECRET, buf.getvalue())

    # {"責務":{"test_error_is_redacted_and_exit_2":"引数の誤りは標準エラーに出て終了コード 2 になり、トークンの値を含まないことを確かめる"},
    #  "処理":["不明な引数を渡し、標準エラーの文を集める","終了コードが 2 で、トークンの値が無いか確かめる"],"引数":{},"戻り値":[]}
    def test_error_is_redacted_and_exit_2(self):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ha.main(["--repo", "a/b", "--bogus", _SECRET], {"HF_TOKEN": _SECRET})
        self.assertEqual(code, 2)
        self.assertEqual(out.getvalue(), "")
        self.assertNotIn(_SECRET, err.getvalue())


if __name__ == "__main__":
    unittest.main()
