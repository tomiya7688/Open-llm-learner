#!/usr/bin/env python3
# トークナイザの往復検査の試験。小さな tokenizer.json とデータを一時フォルダに作り、合否と不一致の報告を確かめる。
# {"責務":{"TokenizerRoundtripTest":"往復が揃う時の合格、行数の上限、入力の誤りの拒否、符号化できない行の報告を確かめる"},
#  "処理":["小さな BPE と文章を一時フォルダに書く","往復が揃うデータで ok を見る","max_lines で先頭の行だけ検査されることを見る","不正な入力と tokenizer.json の無い場合を拒否されることを見る","語彙に無い文字の行が不一致として報告されることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tokenizer_roundtrip  # noqa: E402
import trainer  # noqa: E402

# hf_tokenizer の試験と同じ小さな語彙。a・b・c の文字だけを持つ。
VOCAB = {"a": 0, "b": 1, "c": 2, "ab": 3, "abc": 4}
MERGES = ["a b", "ab c"]


class TokenizerRoundtripTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに tokenizer.json を書き、データの場所を用意する"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.model_dir = Path(self._tmp.name) / "model"
        self.model_dir.mkdir()
        (self.model_dir / "tokenizer.json").write_text(
            json.dumps({"model": {"type": "BPE", "vocab": VOCAB, "merges": MERGES}}), encoding="utf-8")
        self.dataset = Path(self._tmp.name) / "data.txt"

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _write_dataset(self, lines):
        # {"責務":{"_write_dataset":"行の列を UTF-8 のデータファイルに書く"},"引数":{"lines":"書く行の列"}}
        self.dataset.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def _req(self, **extra):
        # {"責務":{"_req":"試験用の要求の辞書を作る（追加の項目で上書きできる）"},"引数":{"extra":"追加・上書きする項目"},"戻り値":"要求の辞書"}
        req = {"model_dir": str(self.model_dir), "dataset": str(self.dataset)}
        req.update(extra)
        return req

    def test_roundtrip_passes_for_covered_lines(self):
        # {"責務":{"test_roundtrip_passes_for_covered_lines":"語彙だけで書かれた行は元に戻り、ok が真で 2 行検査されること"}}
        self._write_dataset(["abc", "ab"])
        out = tokenizer_roundtrip.check_roundtrip(self._req())
        self.assertTrue(out["ok"])
        self.assertEqual(out["lines_checked"], 2)
        self.assertEqual(out["mismatches"], 0)
        self.assertEqual(out["examples"], [])

    def test_max_lines_checks_only_the_first_line(self):
        # {"責務":{"test_max_lines_checks_only_the_first_line":"max_lines=1 の時、先頭の一行だけ検査されること"}}
        self._write_dataset(["abc", "xyz"])
        out = tokenizer_roundtrip.check_roundtrip(self._req(max_lines=1))
        self.assertEqual(out["lines_checked"], 1)
        self.assertTrue(out["ok"])

    def test_unknown_characters_are_reported_as_mismatches(self):
        # {"責務":{"test_unknown_characters_are_reported_as_mismatches":"語彙に無い文字の行は符号化できず不一致として報告され、空の行は数えないこと"}}
        # hf_tokenizer.encode は語彙に無く、バイトの ID も無い文字で InputError を出すので、その行は不一致になる
        self._write_dataset(["abc", "", "xyz", "ab"])
        out = tokenizer_roundtrip.check_roundtrip(self._req(max_mismatches_reported=1))
        self.assertEqual(out["lines_checked"], 3)
        self.assertEqual(out["mismatches"], 1)
        self.assertFalse(out["ok"])
        self.assertEqual(out["examples"], [{"line": 3, "text": "xyz", "back": ""}])

    def test_invalid_max_lines_is_refused(self):
        # {"責務":{"test_invalid_max_lines_is_refused":"max_lines が 0・10001・True の時、InputError になること"}}
        self._write_dataset(["abc"])
        for bad in (0, 10001, True):
            with self.subTest(max_lines=bad):
                with self.assertRaises(trainer.InputError):
                    tokenizer_roundtrip.check_roundtrip(self._req(max_lines=bad))

    def test_missing_tokenizer_json_is_refused(self):
        # {"責務":{"test_missing_tokenizer_json_is_refused":"tokenizer.json の無いフォルダを指定すると InputError になること"}}
        self._write_dataset(["abc"])
        empty = Path(self._tmp.name) / "empty"
        empty.mkdir()
        with self.assertRaises(trainer.InputError):
            tokenizer_roundtrip.check_roundtrip(self._req(model_dir=str(empty)))


if __name__ == "__main__":
    unittest.main()
