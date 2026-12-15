# Ollama の Modelfile の文面（ollama_modelfile.py・U3715）の試験。
import unittest

import ollama_modelfile as om


# {"責務":{"OllamaModelfileTest":"Modelfile の形、任意の項目、パスと値の拒否を確かめる"}}
class OllamaModelfileTest(unittest.TestCase):
    # {"責務":{"test_from_only":"パスだけの時に FROM の 1 行だけになることを確かめる"},
    #  "処理":["パスだけを与えて文面を比べる"],"引数":{},"戻り値":[]}
    def test_from_only(self):
        self.assertEqual(om.modelfile_text("/models/a.gguf"), "FROM /models/a.gguf\n")

    # {"責務":{"test_full_modelfile":"SYSTEM と PARAMETER を含む文面の全体を確かめる"},
    #  "処理":["SYSTEM・数値・小数・文字列の PARAMETER を与えて完全一致を比べる"],"引数":{},"戻り値":[]}
    def test_full_modelfile(self):
        text = om.modelfile_text(
            "/m/x.gguf",
            system_prompt="あなたは親切です",
            parameters={"temperature": 0.7, "num_ctx": 2048, "stop": "</s>"},
        )
        expected = (
            "FROM /m/x.gguf\n"
            'SYSTEM """あなたは親切です"""\n'
            "PARAMETER temperature 0.7\n"
            "PARAMETER num_ctx 2048\n"
            'PARAMETER stop "</s>"\n'
        )
        self.assertEqual(text, expected)

    # {"責務":{"test_string_value_escaped":"文字列の値の引用符と円記号が書き直されることを確かめる"},
    #  "処理":["引用符と円記号を含む値を与える"],"引数":{},"戻り値":[]}
    def test_string_value_escaped(self):
        text = om.modelfile_text("/m/x.gguf", parameters={"stop": 'a"b\\c'})
        self.assertIn('PARAMETER stop "a\\"b\\\\c"\n', text)

    # {"責務":{"test_bad_path_rejected":"改行を含むパス・空のパス・str でないパスが拒否されることを確かめる"},
    #  "処理":["改行・空白だけ・None を与える"],"引数":{},"戻り値":[]}
    def test_bad_path_rejected(self):
        for bad in ("/m/a\n.gguf", "/m/a\r.gguf", "   ", None):
            with self.assertRaises(ValueError):
                om.modelfile_text(bad)

    # {"責務":{"test_bad_parameter_name_rejected":"^[a-z_]+$ に合わない名前が拒否されることを確かめる"},
    #  "処理":["大文字・数字・空白・改行を含む名前を与える"],"引数":{},"戻り値":[]}
    def test_bad_parameter_name_rejected(self):
        for bad in ("Temp", "num1", "a b", "stop\n", ""):
            with self.assertRaises(ValueError):
                om.modelfile_text("/m/x.gguf", parameters={bad: 1})

    # {"責務":{"test_bad_parameter_value_rejected":"bool・NaN・改行を含む値が拒否されることを確かめる"},
    #  "処理":["bool・無限大・改行入りの文字列・リストを与える"],"引数":{},"戻り値":[]}
    def test_bad_parameter_value_rejected(self):
        for bad in (True, float("nan"), float("inf"), "a\nb", ["x"]):
            with self.assertRaises(ValueError):
                om.modelfile_text("/m/x.gguf", parameters={"temperature": bad})

    # {"責務":{"test_system_prompt_rejected":"三連引用符を含む SYSTEM と str でない SYSTEM が拒否されることを確かめる"},
    #  "処理":["三連引用符入りと数値の system_prompt を与える"],"引数":{},"戻り値":[]}
    def test_system_prompt_rejected(self):
        with self.assertRaises(ValueError):
            om.modelfile_text("/m/x.gguf", system_prompt='a """ b')
        with self.assertRaises(ValueError):
            om.modelfile_text("/m/x.gguf", system_prompt=3)

    # {"責務":{"test_parameters_must_be_dict":"parameters が dict でない時に拒否されることを確かめる"},
    #  "処理":["list を parameters に与える"],"引数":{},"戻り値":[]}
    def test_parameters_must_be_dict(self):
        with self.assertRaises(ValueError):
            om.modelfile_text("/m/x.gguf", parameters=[("temperature", 1)])


if __name__ == "__main__":
    unittest.main()
