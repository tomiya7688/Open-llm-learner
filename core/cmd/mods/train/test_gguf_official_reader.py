#!/usr/bin/env python3
# リポジトリの GGUF 書き出し（trainer.write_gguf）の出力を、公式の gguf パッケージの読み取り器で読めるか確かめる試験。
# {"責務":{"GgufOfficialReaderTest":"最小の入力で書いた GGUF を、公式の gguf.GGUFReader で開き、版・先頭の文字・テンソル名を読めることを確かめる"},
#  "処理":["gguf が import できない時は全体を skip する","小さな重みを trainer.write_gguf で一時フォルダに書く","先頭の 4 バイトと版、テンソル名を gguf.GGUFReader で読んで比べる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"tempfile.mkdtemp() の一時フォルダに書く（試験の後で削除する）","ネットワーク":"なし"}}
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import gguf  # noqa: E402
except ImportError:  # 公式の読み取り器が無い環境では、この試験を飛ばす
    gguf = None

try:
    import torch  # noqa: E402
    import trainer  # noqa: E402
except ImportError:  # 書き出しに必要な torch が無い環境では、この試験を飛ばす
    torch = None
    trainer = None


@unittest.skipIf(gguf is None, "gguf パッケージが無いため飛ばす")
@unittest.skipIf(torch is None or trainer is None, "torch または trainer が読み込めないため飛ばす")
class GgufOfficialReaderTest(unittest.TestCase):
    # {"責務":{"GgufOfficialReaderTest":"リポジトリの GGUF 書き出しの出力を、公式の読み取り器で読めることを確かめる"},
    #  "処理":["一時フォルダを作り、試験の後で削除する","最小の重みを書き出し、読み取り器で開く"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダに GGUF を書いて削除する"}}

    def setUp(self):
        # {"責務":{"setUp":"試験ごとに一時フォルダを作る"},
        #  "処理":["tempfile.mkdtemp() で空のフォルダを作り、self.tmp_dir に保存する"],
        #  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダを作る"}}
        self.tmp_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp_dir, ignore_errors=True)

    def _write_tiny_gguf(self):
        # {"責務":{"_write_tiny_gguf":"最小の重みと項目を、リポジトリの書き出し関数で GGUF にする"},
        #  "処理":["2 つの小さな重みを用意する","trainer.write_gguf で一時フォルダに書く"],
        #  "引数":{},"戻り値":{"str":"書いた GGUF のパス"},"副作用":{"ファイル":"一時フォルダに GGUF を書く"}}
        # 最小の入力で足りるため、実モデルは使わない
        state = {"tok.weight": torch.arange(6, dtype=torch.float32).reshape(2, 3),
                 "head.bias": torch.tensor([0.5, -1.0])}
        meta = {"general.architecture": "open-llm-learner"}
        path = Path(self.tmp_dir) / "tiny.gguf"
        trainer.write_gguf(str(path), state, meta)
        return str(path)

    def test_magic_and_version_are_readable(self):
        # {"責務":{"test_magic_and_version_are_readable":"先頭の GGUF の文字と版 3 を、公式の読み取り器で確かめる"},
        #  "処理":["GGUF を書く","先頭 4 バイトが b'GGUF' であることを確かめる","gguf.GGUFReader の GGUF.version の値が 3 であることを確かめる"],
        #  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダの GGUF を読むだけ"},
        #  "エラー":{"AssertionError":"先頭の文字・版が期待と違う時"}}
        path = self._write_tiny_gguf()
        with open(path, "rb") as f:
            head = f.read(8)
        self.assertEqual(head[:4], b"GGUF")
        reader = gguf.GGUFReader(path)
        version = int(reader.fields["GGUF.version"].parts[-1][0])
        self.assertEqual(version, 3)

    def test_at_least_one_tensor_name_is_readable(self):
        # {"責務":{"test_at_least_one_tensor_name_is_readable":"公式の読み取り器で、書いたテンソル名が少なくとも 1 つ読めることを確かめる"},
        #  "処理":["GGUF を書く","gguf.GGUFReader でテンソルを読む","テンソル名の集合に 'tok.weight' と 'head.bias' が含まれることを確かめる"],
        #  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダの GGUF を読むだけ"},
        #  "エラー":{"AssertionError":"テンソル名が 1 つも読めない時、または期待の名前が無い時"}}
        path = self._write_tiny_gguf()
        reader = gguf.GGUFReader(path)
        names = {t.name for t in reader.tensors}
        self.assertTrue(names)
        self.assertIn("tok.weight", names)
        self.assertIn("head.bias", names)


if __name__ == "__main__":
    unittest.main()
