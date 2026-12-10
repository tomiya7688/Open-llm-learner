#!/usr/bin/env python3
# Markdown とコードの入力（U265）の試験。拡張子の種類、見出し・コードブロック・字下げの保持、フォルダへの取り込みを確かめる。
# {"責務":{"TextInputTest":"種類の判定、揃えの規則、フォルダの読込みへの取り込み、UTF-8 でない入力の拒否を確かめる"},
#  "処理":["拡張子の種類を見る","Markdown のコードブロックの中が変わらないことを見る","字下げと改行の揃えを見る","フォルダに混ぜて読む"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textinput  # noqa: E402
import trainer  # noqa: E402


class TextInputTest(unittest.TestCase):
    # {"責務":{"TextInputTest":"Markdown・コードの入力の規則を確かめる"},"処理":["種類と揃えを見る"],"引数":[],"戻り値":[]}

    def test_extensions_map_to_kinds(self):
        # 学習に使う拡張子と、使わない拡張子（画像など）を区別する
        self.assertEqual(textinput.accepted_kind("a.txt"), "text")
        self.assertEqual(textinput.accepted_kind("notes/a.MD"), "markdown")
        self.assertEqual(textinput.accepted_kind("x/main.go"), "code")
        self.assertIsNone(textinput.accepted_kind("pic.png"))
        self.assertIsNone(textinput.accepted_kind("noext"))

    def test_text_is_unchanged(self):
        # .txt はバイト列をそのまま使う（既存の成果物の大きさと一致させる）
        raw = b"a \r\n b\r\n"
        self.assertEqual(textinput.normalize(raw, "text"), raw)

    def test_markdown_keeps_fenced_block_exactly(self):
        # コードブロックの中の行末の空白と字下げは残し、外の行末の空白は取る
        src = "# 見出し   \r\n\r\n```py\r\ndef f():   \r\n    return 1\r\n```\r\n本文  \r\n"
        out = textinput.normalize(src.encode("utf-8"), "markdown").decode("utf-8")
        self.assertIn("# 見出し\n", out)
        self.assertIn("def f():   \n    return 1\n", out)
        self.assertIn("本文\n", out)
        self.assertNotIn("\r", out)

    def test_code_keeps_indentation_and_drops_bom(self):
        # BOM を取り、改行を揃え、字下げは変えない
        src = b"\xef\xbb\xbfif x:\r\n    y = 1  \r\n"
        out = textinput.normalize(src, "code")
        self.assertEqual(out, b"if x:\n    y = 1\n")

    def test_folder_dataset_mixes_text_markdown_and_code(self):
        # フォルダの読込みに .md と .py が入り、対象外の拡張子は入らない
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("alpha", encoding="utf-8")
            (root / "b.md").write_text("# beta\n", encoding="utf-8")
            (root / "c.py").write_text("gamma = 1\n", encoding="utf-8")
            (root / "d.png").write_bytes(b"\x89PNG")
            raw = trainer.read_dataset_bytes(str(root))
            text = raw.decode("utf-8")
            self.assertIn("alpha", text)
            self.assertIn("# beta", text)
            self.assertIn("gamma = 1", text)
            self.assertNotIn("PNG", text)
            names = [f["path"] for f in trainer.dataset_listing(str(root))]
            self.assertEqual(names, ["a.txt", "b.md", "c.py"])

    def test_non_utf8_input_is_refused(self):
        # UTF-8 でない Markdown は入力の誤りとして拒否する
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "bad.md").write_bytes(b"\xff\xfe\x00 bad")
            with self.assertRaises(trainer.InputError):
                trainer.read_dataset_bytes(tmp)


    def test_dataset_reader_uses_the_same_rules(self):
        # データセットの共通読込み（datasets.open_dataset）も、同じ拡張子と揃えの規則で読む
        import datasets
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("# 題\r\n\r\n```\r\n  字下げ  \r\n```\r\n", encoding="utf-8")
            (root / "b.png").write_bytes(b"\x89PNG")
            with datasets.open_dataset(str(root)) as f:
                text = f.read()
            self.assertIn("# 題\n", text)
            self.assertIn("  字下げ  \n", text)
            self.assertNotIn("\r", text)
            self.assertNotIn("PNG", text)


if __name__ == "__main__":
    unittest.main()
