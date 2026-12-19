# パッケージの会話の指示の往復試験（Z133）。保存 → 読み（package_describe）→ 空白で上書き → 読みで無し、の順を確かめる。
# {"責務":{"module":"会話の指示の保存・読み・削除（空白での上書き）の往復を、N-gram の小さな会話モデルのパッケージで確かめる"},
#  "処理":["N-gram の会話モデルを一時フォルダに学習し、パッケージを組み立てる","指示を保存し、読みで有り・内容有りと返ることを確かめる","空白だけで上書きし、ファイルが消えることを確かめる","読みで無し（exists・has_content とも false）と返ることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import os
import tempfile
import unittest

import ngram
import package

ROWS_TEXT = "the team scored a goal\nthe player won the match\nadd salt to the hot pan\n"
SAVED_INSTRUCTION = "簡潔に答えてください"


class PackagePromptRoundtripTest(unittest.TestCase):
    # 保存・読み・空白での上書き・読みで無しの流れを、小さな会話モデルのパッケージで確かめる

    # {"責務":{"setUpClass":"一時フォルダに会話モデルを学習し、試験用のパッケージを一つ組み立てる"},"処理":["コーパスを書く","N-gram で会話モデルを学習する","package_build でパッケージを組み立てる"],"引数":{},"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
    @classmethod
    def setUpClass(cls):
        # 一時フォルダに会話モデルを学習し、パッケージを一つ組み立てる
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

    # {"責務":{"tearDownClass":"試験用の一時フォルダを片付ける"},"処理":["一時フォルダを削除する"],"引数":{},"戻り値":[],"副作用":{"ファイル":"一時フォルダを消す"}}
    @classmethod
    def tearDownClass(cls):
        # 一時フォルダを片付ける
        cls.tmp.cleanup()

    # {"責務":{"setUp":"試験ごとに指示ファイルを消し、前の試験の影響を残さない"},"処理":["指示ファイルがあれば消す"],"引数":{},"戻り値":[],"副作用":{"ファイル":"system_prompt.txt を消す（あれば）"}}
    def setUp(self):
        # 試験ごとに指示ファイルを消し、前の試験の影響を残さない
        if os.path.exists(self.file):
            os.remove(self.file)

    # {"責務":{"test_save_read_blank_read":"保存→読み（有り）→空白で上書き→読み（無し）の順に、指示の有無と本文の非表示を確かめる"},"処理":["指示を保存し、読みで exists・has_content が true と返ることを確かめる","読みの戻り値に本文が現れないことを確かめる","空白だけで保存し、ファイルが消えて戻り値が false になることを確かめる","空白の後の読みで exists・has_content が false と返ることを確かめる"],"引数":{},"戻り値":[]}
    def test_save_read_blank_read(self):
        # 1. 保存して読む：有り・内容有りで、本文は読みに出ない
        saved = package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": SAVED_INSTRUCTION})
        self.assertEqual(saved, {"exists": True, "has_content": True})
        described = package.package_describe({"package_dir": self.pkg})
        self.assertEqual(described["system_prompt_file"], {"exists": True, "has_content": True})
        self.assertNotIn(SAVED_INSTRUCTION, repr(described))

        # 2. 空白だけで上書きする：ファイルが消え、戻り値は無し
        blank = package.package_system_prompt_save({"package_dir": self.pkg, "system_prompt": " \n\t "})
        self.assertEqual(blank, {"exists": False, "has_content": False})
        self.assertFalse(os.path.exists(self.file))

        # 3. 空白の後に読む：無し（exists・has_content とも false）
        after = package.package_describe({"package_dir": self.pkg})
        self.assertEqual(after["system_prompt_file"], {"exists": False, "has_content": False})


if __name__ == "__main__":
    unittest.main()
