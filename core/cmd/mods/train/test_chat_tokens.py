# chat_tokens の試験（U555）。
import json
import os
import tempfile
import unittest

from chat_tokens import count_tokens


def _write(d, vocab, merges):
    with open(os.path.join(d, "tokenizer.json"), "w", encoding="utf-8") as f:
        json.dump({"model": {"type": "BPE", "vocab": vocab, "merges": merges}}, f)


class ChatTokensTest(unittest.TestCase):
    def test_real_count_with_merges(self):
        with tempfile.TemporaryDirectory() as d:
            _write(d, {"a": 0, "b": 1, "ab": 2}, ["a b"])
            r = count_tokens(d, "abab")
            self.assertEqual(r, {"tokens": 2, "token_source": "tokenizer"})

    def test_fallback_without_file(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(count_tokens(d, "あい"), {"tokens": 6, "token_source": "fallback"})
        self.assertEqual(count_tokens(None, "abc")["token_source"], "fallback")

    def test_fallback_on_broken_json_and_unknown_char(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "tokenizer.json"), "w") as f:
                f.write("{")
            self.assertEqual(count_tokens(d, "ab")["token_source"], "fallback")
            _write(d, {"a": 0}, [])
            self.assertEqual(count_tokens(d, "ab"), {"tokens": 2, "token_source": "fallback"})


if __name__ == "__main__":
    unittest.main()
