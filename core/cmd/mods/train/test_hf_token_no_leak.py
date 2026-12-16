# Hugging Face トークンが出力・例外文に残らないことの試験（hf_token_source・hf_cli_args・V4115）。
# トークンは偽の値を使い、通信もファイルの書込みもしない。
import contextlib
import io
import unittest

import hf_cli_args as ha
import hf_token_source as hts

# 試験用の偽のトークン（実在の値ではない）
FAKE_TOKEN = "hf_TESTTOKEN_123"


# {"責務":{"HfTokenNoLeakTest":"トークンの値が、解析結果・標準出力・標準エラー・例外文のどこにも現れないことを確かめる"}}
class HfTokenNoLeakTest(unittest.TestCase):
    # {"責務":{"test_token_from_env_returns_value_only_to_caller":"token_from_env が値を返し、空白だけの値は None になることを確かめる"},
    #  "処理":["偽のトークンを含む対応表から値が取れるか確かめる","空白だけの値が None になるか確かめる"],"引数":{},"戻り値":[]}
    def test_token_from_env_returns_value_only_to_caller(self):
        self.assertEqual(hts.token_from_env({"HF_TOKEN": FAKE_TOKEN}), FAKE_TOKEN)
        self.assertIsNone(hts.token_from_env({"HF_TOKEN": "   "}))

    # {"責務":{"test_parse_args_result_has_no_token":"parse_args の戻り値の文字列に、トークンの値が含まれないことを確かめる"},
    #  "処理":["トークンを設定して parse_args を呼ぶ","戻り値の repr に偽のトークンが含まれず、token_set だけが True になるか確かめる"],"引数":{},"戻り値":[]}
    def test_parse_args_result_has_no_token(self):
        result = ha.parse_args(["--repo", "org/model"], {"HF_TOKEN": FAKE_TOKEN})
        self.assertTrue(result["token_set"])
        self.assertNotIn(FAKE_TOKEN, repr(result))
        self.assertNotIn(FAKE_TOKEN, str(result))

    # {"責務":{"test_parse_error_messages_have_no_token":"解析の誤りの例外文に、トークンの値が含まれないことを確かめる"},
    #  "処理":["不明な引数・必須の repo 不足・HF_TOKEN の型の誤りを起こし、例外文を集める","例外文のどれにも偽のトークンが含まれないか確かめる"],"引数":{},"戻り値":[]}
    def test_parse_error_messages_have_no_token(self):
        cases = [
            (["--repo", "org/model", "--bogus", FAKE_TOKEN], {"HF_TOKEN": FAKE_TOKEN}),
            (["--revision", FAKE_TOKEN], {"HF_TOKEN": FAKE_TOKEN}),
            (["--repo", FAKE_TOKEN], {"HF_TOKEN": FAKE_TOKEN}),
            (["--repo", "org/model"], {"HF_TOKEN": FAKE_TOKEN.encode("utf-8")}),
            (["--repo", "org/model", "--out-dir="], {"HF_TOKEN": FAKE_TOKEN}),
        ]
        for argv, environ in cases:
            with self.subTest(argv=argv):
                with self.assertRaises(ValueError) as ctx:
                    ha.parse_args(argv, environ)
                self.assertNotIn(FAKE_TOKEN, str(ctx.exception))
                self.assertNotIn(FAKE_TOKEN, repr(ctx.exception))

    # {"責務":{"test_main_output_masks_token":"main の標準出力と標準エラーに、トークンの値が現れないことを確かめる"},
    #  "処理":["トークンを設定し、成功する引数と失敗する引数で main を呼ぶ","出力された文字列に偽のトークンが含まれないか確かめる",
    #          "トークンと同じ文字列を引数の値に渡した時、伏せ字になることを確かめる"],"引数":{},"戻り値":[]}
    def test_main_output_masks_token(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code_ok = ha.main(["--repo", "org/model"], {"HF_TOKEN": FAKE_TOKEN})
            code_bad = ha.main(["--repo", "org/model", "--bogus", FAKE_TOKEN], {"HF_TOKEN": FAKE_TOKEN})
            # 引数の値としてトークンと同じ文字列を渡すと、表示では伏せ字になる
            code_echo = ha.main(["--repo", "org/model", "--revision", FAKE_TOKEN], {"HF_TOKEN": FAKE_TOKEN})
        self.assertEqual(code_ok, 0)
        self.assertEqual(code_bad, 2)
        self.assertEqual(code_echo, 0)
        self.assertNotIn(FAKE_TOKEN, out.getvalue())
        self.assertNotIn(FAKE_TOKEN, err.getvalue())
        self.assertIn("token_set=True", out.getvalue())
        self.assertIn("revision=***", out.getvalue())

    # {"責務":{"test_redact_replaces_every_occurrence":"redact が文中の全出現を *** に置き換え、元の文字列を変えないことを確かめる"},
    #  "処理":["二回含む文字列を伏せ字にし、両方が *** になるか確かめる","引数の文字列が変わらないか確かめる"],"引数":{},"戻り値":[]}
    def test_redact_replaces_every_occurrence(self):
        text = f"a {FAKE_TOKEN} b {FAKE_TOKEN}"
        masked = hts.redact(text, FAKE_TOKEN)
        self.assertEqual(masked, "a *** b ***")
        self.assertEqual(text, f"a {FAKE_TOKEN} b {FAKE_TOKEN}")


if __name__ == "__main__":
    unittest.main()
