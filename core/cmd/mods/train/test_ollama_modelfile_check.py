# Ollama 用 Modelfile の文法検査（ollama_modelfile.check_modelfile・V4114）の試験。Ollama は使わず、文面だけを検査する。
import unittest

import ollama_modelfile as om


# {"責務":{"OllamaModelfileCheckTest":"正しい Modelfile が通り、FROM の無し・未知の命令・引用符の閉じ忘れが誤りとして見つかることを確かめる"}}
class OllamaModelfileCheckTest(unittest.TestCase):
    # {"責務":{"test_generated_modelfile_passes":"modelfile_text が作った文面が検査に通ることを確かめる"},
    #  "処理":["SYSTEM（改行と引用符を含む）と PARAMETER（数と文字列）を付けて作る","check_modelfile が空の list を返すか確かめる"],"引数":{},"戻り値":[]}
    def test_generated_modelfile_passes(self):
        text = om.modelfile_text(
            "/models/m-q4.gguf",
            system_prompt='1行目\n2行目 "引用"',
            parameters={"temperature": 0.7, "num_ctx": 2048, "stop_word": 'a"b'},
        )
        self.assertEqual(om.check_modelfile(text), [])

    # {"責務":{"test_minimal_valid_examples":"FROM だけの文面と、注釈・空行を含む正しい文面が通ることを確かめる"},
    #  "処理":["FROM のみの文面が通るか確かめる","# の注釈と空行を含み、複数行の SYSTEM を持つ文面が通るか確かめる"],"引数":{},"戻り値":[]}
    def test_minimal_valid_examples(self):
        self.assertEqual(om.check_modelfile("FROM /models/a.gguf\n"), [])
        text = (
            "# 注釈の行\n"
            "\n"
            "FROM /models/a.gguf\n"
            'SYSTEM """一行目\n'
            '二行目\n'
            '"""\n'
            "PARAMETER top_k 40\n"
        )
        self.assertEqual(om.check_modelfile(text), [])

    # {"責務":{"test_missing_from_is_reported":"FROM の行が無い文面が誤りになり、FROM が空の時も誤りになることを確かめる"},
    #  "処理":["FROM の無い文面が FROM の誤りを返すか確かめる","FROM の値が空の文面が行番号つきの誤りを返すか確かめる"],"引数":{},"戻り値":[]}
    def test_missing_from_is_reported(self):
        errors = om.check_modelfile('SYSTEM """x"""\nPARAMETER top_k 40\n')
        self.assertEqual(len(errors), 1)
        self.assertIn("FROM", errors[0])
        errors = om.check_modelfile("FROM\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("1行目", errors[0])
        self.assertIn("FROM", errors[0])

    # {"責務":{"test_unknown_command_is_reported":"Ollama の文法にない命令が、その行番号つきで誤りになることを確かめる"},
    #  "処理":["未知の命令 FOO を含む文面を検査し、2 行目の誤りが返るか確かめる","既知の命令の大文字・小文字が区別されないか確かめる"],"引数":{},"戻り値":[]}
    def test_unknown_command_is_reported(self):
        errors = om.check_modelfile("FROM /models/a.gguf\nFOO bar\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("2行目", errors[0])
        self.assertIn("FOO", errors[0])
        self.assertEqual(om.check_modelfile("from /models/a.gguf\nparameter top_k 40\n"), [])

    # {"責務":{"test_unclosed_quotes_are_reported":"三連引用符と一重の引用符の閉じ忘れが誤りになり、エスケープされた引用符は閉じとして数えないことを確かめる"},
    #  "処理":["SYSTEM の三連引用符が閉じない文面を検査する","PARAMETER の一重の引用符が閉じない文面を検査する","\\\" だけでは閉じないことを確かめる"],"引数":{},"戻り値":[]}
    def test_unclosed_quotes_are_reported(self):
        errors = om.check_modelfile('FROM /models/a.gguf\nSYSTEM """abc\n')
        self.assertEqual(len(errors), 1)
        self.assertIn("2行目", errors[0])
        self.assertIn('"""', errors[0])
        errors = om.check_modelfile('FROM /models/a.gguf\nPARAMETER stop_word "abc\n')
        self.assertEqual(len(errors), 1)
        self.assertIn("2行目", errors[0])
        # 閉じ引用符が \" だけで、閉じていない時も誤りになる
        errors = om.check_modelfile('FROM /models/a.gguf\nPARAMETER stop_word "abc\\"\n')
        self.assertEqual(len(errors), 1)

    # {"責務":{"test_non_str_input_is_rejected":"str 以外の入力を ValueError にすることを確かめる"},
    #  "処理":["None と bytes を渡し、ValueError になるか確かめる"],"引数":{},"戻り値":[]}
    def test_non_str_input_is_rejected(self):
        with self.assertRaises(ValueError):
            om.check_modelfile(None)
        with self.assertRaises(ValueError):
            om.check_modelfile(b"FROM /a.gguf\n")


if __name__ == "__main__":
    unittest.main()
