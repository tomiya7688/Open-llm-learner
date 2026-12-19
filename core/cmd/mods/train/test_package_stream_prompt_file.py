# 段階応答（package_stream）が保存済みの会話の指示（system_prompt.txt）を読む試験（Z123）。要求に指示が無い時はファイルを使い、要求の指示があればそれを優先し、package_run と同じ規則になることを確かめる。
# {"責務":{"module":"package_stream が system_prompt.txt を会話の指示にすることを、N-gram の小さな会話モデルで確かめる"}, "処理":["N-gram の会話モデルを一時フォルダに学習し、パッケージを組み立てる","ngram.generate_iter に渡った要求の文字列を記録し、指示の入り方を確かめる","要求の指示が優先されること、空の要求と空のファイルの扱い、ファイルが無い時の従来どおりを確かめる","package_run と同じ要求の文字列になることを確かめる"], "引数":{}, "戻り値":"なし（失敗時は unittest の失敗）", "副作用":"一時フォルダに書く"}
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


class PackageStreamPromptFileTest(unittest.TestCase):
    # 保存済みの会話の指示を package_stream が使うことを、小さな会話モデルで確かめる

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

    def _stream_capturing(self, req):
        # ngram.generate_iter に渡った要求を記録しつつ、本物の段階生成を行い、連結した応答を返す
        original = ngram.generate_iter
        seen = []

        def spy(table, prompt_bytes, *args, **kwargs):
            # 第二引数は要求の UTF-8 のバイト列
            seen.append(prompt_bytes.decode("utf-8"))
            return original(table, prompt_bytes, *args, **kwargs)

        with mock.patch.object(ngram, "generate_iter", side_effect=spy):
            pieces = list(package.package_stream(req))
        return "".join(pieces), seen

    # {"責務":{"test_saved_file_used_without_request_prompt":"要求に指示が無い時、保存された system_prompt.txt が利用者の文の前に入ることを確かめる"}, "処理":["指示ファイルを保存し、system_prompt を付けずに package_stream を呼ぶ","会話モデルに渡った要求が、保存した指示の後に利用者の文が続くことを確かめる"],"引数":{},"戻り値":[]}
    def test_saved_file_used_without_request_prompt(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        _, seen = self._stream_capturing({"package_dir": self.pkg, "text": USER_TEXT})
        self.assertEqual(seen, [SAVED_INSTRUCTION + "\n" + USER_TEXT])

    # {"責務":{"test_request_prompt_overrides_saved_file":"要求に system_prompt がある時は、保存された指示を使わず要求の指示を優先することを確かめる"}, "処理":["指示ファイルを保存し、別の system_prompt を付けて package_stream を呼ぶ","会話モデルに渡った要求が、要求の指示で始まり保存した指示を含まないことを確かめる"],"引数":{},"戻り値":[]}
    def test_request_prompt_overrides_saved_file(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        _, seen = self._stream_capturing({"package_dir": self.pkg, "text": USER_TEXT,
                                          "system_prompt": REQUEST_INSTRUCTION})
        self.assertEqual(seen, [REQUEST_INSTRUCTION + "\n" + USER_TEXT])
        self.assertNotIn(SAVED_INSTRUCTION, seen[0])

    # {"責務":{"test_blank_saved_file_adds_nothing":"空白だけの保存ファイルは指示として使わず、要求が利用者の文だけになることを確かめる"}, "処理":["空白だけの内容をファイルに書く","system_prompt を付けずに package_stream を呼ぶ","会話モデルに渡った要求が利用者の文だけであることを確かめる"],"引数":{},"戻り値":[]}
    def test_blank_saved_file_adds_nothing(self):
        with open(self.file, "w", encoding="utf-8") as f:
            f.write("  \n\t ")
        _, seen = self._stream_capturing({"package_dir": self.pkg, "text": USER_TEXT})
        self.assertEqual(seen, [USER_TEXT])

    # {"責務":{"test_missing_file_keeps_old_behavior":"指示ファイルが無い時は、従来どおり利用者の文だけが要求になることを確かめる"}, "処理":["指示ファイルを消した状態で package_stream を呼ぶ","会話モデルに渡った要求が利用者の文だけであることを確かめる"],"引数":{},"戻り値":[]}
    def test_missing_file_keeps_old_behavior(self):
        self.assertFalse(os.path.exists(self.file))
        _, seen = self._stream_capturing({"package_dir": self.pkg, "text": USER_TEXT})
        self.assertEqual(seen, [USER_TEXT])

    # {"責務":{"test_blank_request_prompt_does_not_fall_back_to_file":"要求の system_prompt が空白だけの時は、要求が指示なしとして優先され、保存された指示は使われないことを確かめる"}, "処理":["指示ファイルを保存し、空白だけの system_prompt を付けて package_stream を呼ぶ","会話モデルに渡った要求が利用者の文だけであることを確かめる"],"引数":{},"戻り値":[]}
    def test_blank_request_prompt_does_not_fall_back_to_file(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        _, seen = self._stream_capturing({"package_dir": self.pkg, "text": USER_TEXT, "system_prompt": "  "})
        self.assertEqual(seen, [USER_TEXT])

    # {"責務":{"test_non_string_request_prompt_is_refused":"要求の system_prompt が文字列でない時は、保存された指示に戻らず ValueError で拒否されることを確かめる"}, "処理":["指示ファイルを保存し、数値の system_prompt を付けて package_stream を呼ぶ","ValueError になり、会話モデルが呼ばれないことを確かめる"],"引数":{},"戻り値":[]}
    def test_non_string_request_prompt_is_refused(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        with self.assertRaises(ValueError):
            self._stream_capturing({"package_dir": self.pkg, "text": USER_TEXT, "system_prompt": 3})

    # {"責務":{"test_stream_matches_run_prompt_with_saved_file":"保存された指示がある時、段階応答が package_run と同じ要求の文字列を作ることを確かめる"}, "処理":["指示ファイルを保存し、package_run と package_stream の会話モデルに渡る要求を記録する","両者の要求が同じ文字列であることを確かめる"],"引数":{},"戻り値":[]}
    def test_stream_matches_run_prompt_with_saved_file(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        _, stream_seen = self._stream_capturing({"package_dir": self.pkg, "text": USER_TEXT})
        with mock.patch.object(package, "_write_text", wraps=package._write_text) as spy:
            package.package_run({"package_dir": self.pkg, "text": USER_TEXT})
        run_seen = spy.call_args[0][1]
        self.assertEqual(stream_seen, [run_seen])


if __name__ == "__main__":
    unittest.main()
