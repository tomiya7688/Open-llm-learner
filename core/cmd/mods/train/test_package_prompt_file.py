# パッケージの会話の指示ファイル（system_prompt.txt）の試験（Z103）。保存と、package_describe が有無と内容の有無だけを返すことを確かめる。
# {"責務":{"module":"system_prompt.txt の保存と package_describe の有無表示を、N-gram の小さな会話モデルで確かめる"},
#  "処理":["N-gram の会話モデルを一時フォルダに学習し、パッケージを組み立てる","指示の無い時・空白だけの時・内容がある時の有無表示を確かめる","本文が package_describe の戻り値に含まれないことを確かめる","空白だけの保存でファイルが消え、誤った型は拒否されることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import os
import tempfile
import unittest

import ngram
import package

ROWS_TEXT = "the team scored a goal\nthe player won the match\nadd salt to the hot pan\n"
SECRET_INSTRUCTION = "簡潔に答えてください"


class PackagePromptFileTest(unittest.TestCase):
    # system_prompt.txt の保存と有無の表示を、小さな会話モデルのパッケージで確かめる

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

    # {"責務":{"test_no_file_reports_absent":"指示ファイルが無い時、有無と内容の有無が false であることを確かめる"},
    #  "処理":["ファイルを消した状態で package_describe を呼ぶ"],"引数":{},"戻り値":[]}
    def test_no_file_reports_absent(self):
        res = package.package_describe({"package_dir": self.pkg})
        self.assertEqual(res["system_prompt_file"], {"exists": False, "has_content": False})

    # {"責務":{"test_blank_file_has_no_content":"空白だけの指示ファイルは、ある（exists）が内容は無い（has_content false）と返ることを確かめる"},
    #  "処理":["空白だけの内容をファイルに書く","package_describe の有無を確かめる"],"引数":{},"戻り値":[]}
    def test_blank_file_has_no_content(self):
        with open(self.file, "w", encoding="utf-8") as f:
            f.write("  \n\t ")
        res = package.package_describe({"package_dir": self.pkg})
        self.assertEqual(res["system_prompt_file"], {"exists": True, "has_content": False})

    # {"責務":{"test_content_reported_without_body":"内容のある指示ファイルは has_content が true で、本文は戻り値に現れないことを確かめる"},
    #  "処理":["指示を保存し、package_describe の戻り値を文字列にして本文が無いことを確かめる"],"引数":{},"戻り値":[]}
    def test_content_reported_without_body(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SECRET_INSTRUCTION})
        res = package.package_describe({"package_dir": self.pkg})
        self.assertEqual(res["system_prompt_file"], {"exists": True, "has_content": True})
        self.assertNotIn(SECRET_INSTRUCTION, repr(res))

    # {"責務":{"test_save_writes_trimmed_file":"保存は前後の空白を除いた内容をファイルに書くことを確かめる"},
    #  "処理":["空白の付いた指示を保存し、ファイルの中身を読む"],"引数":{},"戻り値":[]}
    def test_save_writes_trimmed_file(self):
        res = package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": f"  {SECRET_INSTRUCTION}\n"})
        self.assertEqual(res, {"exists": True, "has_content": True})
        with open(self.file, encoding="utf-8") as f:
            self.assertEqual(f.read(), SECRET_INSTRUCTION)

    # {"責務":{"test_blank_save_removes_file":"空白だけの保存は無しとして扱い、古いファイルを消すことを確かめる"},
    #  "処理":["指示を保存してから空白だけで保存し直す","ファイルが消え、無い（false）と返ることを確かめる","None の保存も無し扱いで、ファイルが無くても誤りにならないことを確かめる"],"引数":{},"戻り値":[]}
    def test_blank_save_removes_file(self):
        package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SECRET_INSTRUCTION})
        res = package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": " \n "})
        self.assertEqual(res, {"exists": False, "has_content": False})
        self.assertFalse(os.path.exists(self.file))
        res = package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": None})
        self.assertEqual(res, {"exists": False, "has_content": False})

    # {"責務":{"test_non_string_is_refused":"文字列でない指示は ValueError で拒否され、ファイルを作らないことを確かめる"},
    #  "処理":["数値の指示で保存を呼ぶ","ValueError と、ファイルが無いことを確かめる"],"引数":{},"戻り値":[]}
    def test_non_string_is_refused(self):
        with self.assertRaises(ValueError):
            package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": 3})
        self.assertFalse(os.path.exists(self.file))


if __name__ == "__main__":
    unittest.main()
