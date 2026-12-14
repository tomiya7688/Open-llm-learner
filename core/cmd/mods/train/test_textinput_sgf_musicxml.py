#!/usr/bin/env python3
# 棋譜（.sgf）と楽譜（.musicxml）の入力（U1702）の試験。種類が text になり、中身が変わらないことを確かめる。
# {"責務":{"TextInputSgfMusicxmlTest":"SGF と MusicXML の入力の規則を確かめる"},
#  "処理":["拡張子の種類を見る","大文字の拡張子も同じ種類になることを見る","中身（改行・空白を含む）がそのまま残ることを見る","folder_kind で text として絞り込めることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textinput  # noqa: E402

SGF_SAMPLE = b"(;GM[1]FF[4]SZ[19];B[pd];W[dp] C[good move]\n)\n"
MUSICXML_SAMPLE = (b'<?xml version="1.0" encoding="UTF-8"?>\r\n'
                   b'<score-partwise version="3.1">  \r\n  <part-list/>\r\n</score-partwise>\r\n')


class TextInputSgfMusicxmlTest(unittest.TestCase):
    # {"責務":{"TextInputSgfMusicxmlTest":"SGF と MusicXML の入力の規則を確かめる"},"処理":["種類と中身を見る"],"引数":[],"戻り値":[]}

    def test_sgf_and_musicxml_extensions_map_to_text(self):
        # .sgf と .musicxml は text。大文字の拡張子も text になる
        self.assertEqual(textinput.accepted_kind("game/kifu.sgf"), "text")
        self.assertEqual(textinput.accepted_kind("score.musicxml"), "text")
        self.assertEqual(textinput.accepted_kind("SCORE.MUSICXML"), "text")
        self.assertEqual(textinput.accepted_kind("KIFU.SGF"), "text")

    def test_text_kind_keeps_contents_unchanged(self):
        # text は中身を変えない。SGF の改行や MusicXML の空白・CRLF もそのまま残す
        self.assertEqual(textinput.normalize(SGF_SAMPLE, textinput.accepted_kind("a.sgf")), SGF_SAMPLE)
        self.assertEqual(textinput.normalize(MUSICXML_SAMPLE, textinput.accepted_kind("a.musicxml")), MUSICXML_SAMPLE)

    def test_folder_kind_keeps_text(self):
        # 学習フォルダの絞り込みでは text として通る（許可リストに増やさなくてよい）
        self.assertEqual(textinput.folder_kind(textinput.accepted_kind("a.sgf")), "text")
        self.assertEqual(textinput.folder_kind(textinput.accepted_kind("a.musicxml")), "text")


if __name__ == "__main__":
    unittest.main()
