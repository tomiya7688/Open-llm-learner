import unittest

from neo_ollama_modelfile_check import neo_ollama_modelfile_check


class NeoOllamaModelfileCheckTest(unittest.TestCase):
    # 正常系: FROM の行がちょうど 1 つあれば ok になることを確認する

    def test_single_from_is_ok(self):
        lines = ["FROM ./model.gguf", "PARAMETER temperature 0.7"]
        self.assertEqual(
            neo_ollama_modelfile_check(lines),
            {"ok": True, "problems": []},
        )

    # 範囲境界: FROM が 0 個・2 個以上の場合と、空の集まりを確かめる

    def test_no_from_is_not_ok(self):
        self.assertEqual(
            neo_ollama_modelfile_check(["PARAMETER temperature 0.7"]),
            {"ok": False, "problems": ["FROM の行が無い"]},
        )
        self.assertEqual(
            neo_ollama_modelfile_check([]),
            {"ok": False, "problems": ["FROM の行が無い"]},
        )

    def test_two_or_more_from_is_not_ok(self):
        self.assertEqual(
            neo_ollama_modelfile_check(["FROM a.gguf", "from b.gguf"]),
            {"ok": False, "problems": ["FROM の行が 2 つ以上ある"]},
        )

    def test_word_containing_from_is_not_counted(self):
        self.assertEqual(
            neo_ollama_modelfile_check(["FROMAGE 1", "# FROM 注釈"]),
            {"ok": False, "problems": ["FROM の行が無い"]},
        )

    # 型エラー: list 以外や要素が str でないものは TypeError になることを確認する

    def test_rejects_non_list_with_type_error(self):
        with self.assertRaises(TypeError):
            neo_ollama_modelfile_check("FROM a.gguf")
        with self.assertRaises(TypeError):
            neo_ollama_modelfile_check(None)

    def test_rejects_non_str_item_with_type_error(self):
        with self.assertRaises(TypeError):
            neo_ollama_modelfile_check(["FROM a.gguf", True])
        with self.assertRaises(TypeError):
            neo_ollama_modelfile_check([1])


if __name__ == "__main__":
    unittest.main()
