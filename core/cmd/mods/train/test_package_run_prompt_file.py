# パッケージの応答（package_run）が保存済みの会話の指示（system_prompt.txt）を読む試験（Z112）。要求に指示が無い時はファイルを使い、要求の指示があればそれを優先することを確かめる。
# {"責務":{"module":"package_run が system_prompt.txt を会話の指示にすることを、N-gram の小さな会話モデルで確かめる"}, "処理":["N-gram の会話モデルを一時フォルダに学習し、パッケージを組み立てる","_write_text に渡った要求を記録し、指示の入り方を確かめる","要求の指示が優先されること、空の要求と空のファイルの扱い、ファイルが無い時の従来どおりを確かめる"], "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import os
import tempfile
import unittest
from unittest import mock

import ngram
import package

ROWS_TEXT = "the team scored a goal\nthe player won the match\nadd salt to the hot pan\n"
SAVED_INSTRUCTION = "保存された指示です"
REQUEST_INSTRUCTION = "要求の指示です"
USER_TEXT = "the team"


class PackageRunPromptFileTest(unittest.TestCase):
    # 保存済みの会話の指示を package_run が使うことを、小さな会話モデルで確かめる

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
        cls.file = os.path.join(cls.pkg, package.SYSTEM_PROMPT_FILE)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        # 試験ごとに指示ファイルを消し、前の試験の影響を残さない
        if os.path.exists(self.file):
            os.remove(self.file)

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

    # {"責務":{"test_saved_file_used_without_request_prompt":"要求に指示が無い時、保存された system_prompt.txt が利用者の文の前に入ることを確かめる"}, "処理":["指示ファイルを保存し、system_prompt を付けずに package_run を呼ぶ","会話モデルに渡った要求が、保存した指示の後に利用者の文が続くことを確かめる"],"引数":{},"戻り値":[]}
    def test_saved_file_used_without_request_prompt(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        res, seen = self._run_capturing({"package_dir": self.pkg, "text": USER_TEXT})
        self.assertEqual(res["kind"], "text")
        self.assertEqual(seen, [SAVED_INSTRUCTION + "\n" + USER_TEXT])

    # {"責務":{"test_request_prompt_overrides_saved_file":"要求に system_prompt がある時は、保存された指示を使わず要求の指示を優先することを確かめる"}, "処理":["指示ファイルを保存し、別の system_prompt を付けて package_run を呼ぶ","会話モデルに渡った要求が、要求の指示で始まり保存した指示を含まないことを確かめる"],"引数":{},"戻り値":[]}
    def test_request_prompt_overrides_saved_file(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        _, seen = self._run_capturing({"package_dir": self.pkg, "text": USER_TEXT,
                                       "system_prompt": REQUEST_INSTRUCTION})
        self.assertEqual(seen, [REQUEST_INSTRUCTION + "\n" + USER_TEXT])
        self.assertNotIn(SAVED_INSTRUCTION, seen[0])

    # {"責務":{"test_blank_saved_file_adds_nothing":"空白だけの保存ファイルは指示として使わず、要求が利用者の文だけになることを確かめる"}, "処理":["空白だけの内容をファイルに書く","system_prompt を付けずに package_run を呼ぶ","会話モデルに渡った要求が利用者の文だけであることを確かめる"],"引数":{},"戻り値":[]}
    def test_blank_saved_file_adds_nothing(self):
        with open(self.file, "w", encoding="utf-8") as f:
            f.write("  \n\t ")
        _, seen = self._run_capturing({"package_dir": self.pkg, "text": USER_TEXT})
        self.assertEqual(seen, [USER_TEXT])

    # {"責務":{"test_missing_file_keeps_old_behavior":"指示ファイルが無い時は、従来どおり利用者の文だけが要求になることを確かめる"}, "処理":["指示ファイルを消した状態で package_run を呼ぶ","会話モデルに渡った要求が利用者の文だけであることを確かめる"],"引数":{},"戻り値":[]}
    def test_missing_file_keeps_old_behavior(self):
        self.assertFalse(os.path.exists(self.file))
        _, seen = self._run_capturing({"package_dir": self.pkg, "text": USER_TEXT})
        self.assertEqual(seen, [USER_TEXT])

    # {"責務":{"test_blank_request_prompt_does_not_fall_back_to_file":"要求の system_prompt が空白だけの時は、要求が指示なしとして優先され、保存された指示は使われないことを確かめる"}, "処理":["指示ファイルを保存し、空白だけの system_prompt を付けて package_run を呼ぶ","会話モデルに渡った要求が利用者の文だけであることを確かめる"],"引数":{},"戻り値":[]}
    def test_blank_request_prompt_does_not_fall_back_to_file(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        _, seen = self._run_capturing({"package_dir": self.pkg, "text": USER_TEXT, "system_prompt": "  "})
        self.assertEqual(seen, [USER_TEXT])

    # {"責務":{"test_non_string_request_prompt_is_refused":"要求の system_prompt が文字列でない時は、保存された指示に戻らず ValueError で拒否されることを確かめる"}, "処理":["指示ファイルを保存し、数値の system_prompt を付けて package_run を呼ぶ","ValueError になり、会話モデルが呼ばれないことを確かめる"],"引数":{},"戻り値":[]}
    def test_non_string_request_prompt_is_refused(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        with self.assertRaises(ValueError):
            self._run_capturing({"package_dir": self.pkg, "text": USER_TEXT, "system_prompt": 3})


if __name__ == "__main__":
    unittest.main()
