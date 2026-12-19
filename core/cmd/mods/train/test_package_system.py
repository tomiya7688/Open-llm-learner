# パッケージの応答（package_run）が会話の指示（system_prompt）を読む試験（X71）。指示が要求の前に入ることと、指示が空なら従来どおりであることを確かめる。
# {"責務":{"module":"package_run の text に system_prompt を入れた時の要求の並びと、空の指示の扱いを確かめる"},
#  "処理":["N-gram の会話モデルを一時フォルダに学習し、パッケージを組み立てる","_write_text に渡った要求を記録し、指示が利用者の文の前に入ることを確かめる","指示が空・無しの時は要求が利用者の文だけであることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import os
import tempfile
import unittest
from unittest import mock

import ngram
import package

ROWS_TEXT = "the team scored a goal\nthe player won the match\nadd salt to the hot pan\n"


class PackageSystemPromptTest(unittest.TestCase):
    # 会話の指示を入れた要求と、空の指示の扱いを、N-gram の小さな会話モデルで確かめる

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        src = os.path.join(root, "corpus.txt")
        with open(src, "w", encoding="utf-8") as f:
            f.write(ROWS_TEXT)
        conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": src, "out_dir": conv, "order": 3, "k": 0.1})
        cls.pkg = os.path.join(root, "pkg")
        package.package_build({"out_dir": cls.pkg, "roles": {"conversation": conv}})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _run_capturing(self, req):
        # _write_text に渡った要求を記録しつつ、本物の生成を行う
        original = package._write_text
        seen = []

        def spy(model_dir, prompt, *args, **kwargs):
            seen.append(prompt)
            return original(model_dir, prompt, *args, **kwargs)

        with mock.patch.object(package, "_write_text", side_effect=spy):
            res = package.package_run(req)
        return res, seen

    def test_system_prompt_comes_before_request(self):
        # 指示を入れた要求では、指示が利用者の文の前に置かれ、応答は空でない
        instruction = "丁寧に答えてください"
        res, seen = self._run_capturing({"package_dir": self.pkg, "kind": "text", "text": "the team",
                                         "system_prompt": instruction, "max_new_tokens": 8})
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0], instruction + "\n" + "the team")
        self.assertLess(seen[0].index(instruction), seen[0].index("the team"))
        self.assertEqual(res["kind"], "text")
        self.assertIsInstance(res["text"], str)
        self.assertNotEqual(res["text"].strip(), "")

    def test_blank_system_prompt_keeps_plain_request(self):
        # 指示が空・空白だけ・無しの時は、要求が利用者の文だけになる（従来どおり）
        for req_extra in ({}, {"system_prompt": ""}, {"system_prompt": "   \n"}, {"system_prompt": None}):
            req = {"package_dir": self.pkg, "kind": "text", "text": "the team", "max_new_tokens": 8}
            req.update(req_extra)
            _, seen = self._run_capturing(req)
            self.assertEqual(seen, ["the team"], msg=str(req_extra))

    def test_stream_system_prompt_comes_before_request(self):
        # 段階応答（package_stream）でも、指示が利用者の文の前に入り、応答が空でないことを確かめる
        instruction = "丁寧に答えてください"
        seen = []
        original = ngram.generate_iter

        def spy(table, prompt_bytes, *args, **kwargs):
            seen.append(prompt_bytes.decode("utf-8"))
            return original(table, prompt_bytes, *args, **kwargs)

        with mock.patch.object(ngram, "generate_iter", side_effect=spy):
            pieces = list(package.package_stream({"package_dir": self.pkg, "kind": "text", "text": "the team",
                                                  "system_prompt": instruction, "max_new_tokens": 8}))
        self.assertEqual(seen, [instruction + "\n" + "the team"])
        self.assertLess(seen[0].index(instruction), seen[0].index("the team"))
        self.assertNotEqual("".join(pieces).strip(), "")

    def test_stream_blank_system_prompt_keeps_plain_request(self):
        # 段階応答で指示が空・空白だけ・無しの時は、要求が利用者の文だけになる（従来どおり）
        for req_extra in ({}, {"system_prompt": ""}, {"system_prompt": "   \n"}, {"system_prompt": None}):
            seen = []
            original = ngram.generate_iter

            def spy(table, prompt_bytes, *args, _seen=seen, _orig=original, **kwargs):
                _seen.append(prompt_bytes.decode("utf-8"))
                return _orig(table, prompt_bytes, *args, **kwargs)

            req = {"package_dir": self.pkg, "kind": "text", "text": "the team", "max_new_tokens": 8}
            req.update(req_extra)
            with mock.patch.object(ngram, "generate_iter", side_effect=spy):
                list(package.package_stream(req))
            self.assertEqual(seen, ["the team"], msg=str(req_extra))

    def test_stream_non_string_system_prompt_is_refused(self):
        # 段階応答でも、文字列でない指示は生成の前に ValueError で拒否する
        with self.assertRaises(ValueError):
            list(package.package_stream({"package_dir": self.pkg, "kind": "text", "text": "the team",
                                         "system_prompt": 123}))

    def test_non_string_system_prompt_is_refused(self):
        # 文字列でない指示は、生成の前に ValueError で拒否する
        with self.assertRaises(ValueError):
            package.package_run({"package_dir": self.pkg, "kind": "text", "text": "the team",
                                 "system_prompt": 123})


if __name__ == "__main__":
    unittest.main()
