# split_scenes の試験。目印の行の先頭だけで区切ることと、不正入力の ValueError を確かめる。
# 外部の辞書や形態素解析は使わない。

import unittest

from scene_tools import split_scenes


# 場所と時刻の見出し行を目印にした脚本の例。
SCRIPT = "場所: 駅\n人が歩く\n夜\n静かな部屋\n場所: 公園\n鳥が鳴く\n"


# split_scenes の正常系・境界・不正入力を試験する。
class SplitScenesTest(unittest.TestCase):

    # 目印の行ごとに場面が分かれ、見出し行から始まることを確かめる。
    def test_split_at_markers(self):
        scenes = split_scenes(SCRIPT, ["場所:", "夜"])
        self.assertEqual(
            scenes,
            ["場所: 駅\n人が歩く", "夜\n静かな部屋", "場所: 公園\n鳥が鳴く"],
        )

    # 目印より前の文は、最初の場面として残る。
    def test_preamble_kept_as_first_scene(self):
        scenes = split_scenes("前書き\n場所: 駅\n本文", ["場所:"])
        self.assertEqual(scenes, ["前書き", "場所: 駅\n本文"])

    # 目印の語が無い時は、全体を一つの場面にする。
    def test_no_markers_gives_one_scene(self):
        scenes = split_scenes("一行目\n二行目", [])
        self.assertEqual(scenes, ["一行目\n二行目"])

    # 目印が一つも現れない文章も、全体を一つの場面にする。
    def test_markers_absent_in_text(self):
        scenes = split_scenes("一行目\n二行目", ["場所:"])
        self.assertEqual(scenes, ["一行目\n二行目"])

    # 文章の途中に目印の語があっても区切らない（行の先頭だけを見る）。
    def test_marker_inside_line_not_split(self):
        scenes = split_scenes("彼は夜に歩いた\n場所: 駅", ["夜"])
        self.assertEqual(scenes, ["彼は夜に歩いた\n場所: 駅"])

    # 行頭の空白を除いて目印を判定し、場面の中身は改変しない。
    def test_leading_spaces_before_marker(self):
        scenes = split_scenes("前\n  夜\n本文", ["夜"])
        self.assertEqual(scenes, ["前", "  夜\n本文"])

    # 空白だけの場面（目印の前の空行など）は捨てる（境界）。
    def test_blank_scenes_removed(self):
        scenes = split_scenes("\n\n場所: A\n本文", ["場所:"])
        self.assertEqual(scenes, ["場所: A\n本文"])

    # 目印の行だけで本文が無い場面も、見出しが残るので捨てない。
    def test_heading_only_scene_kept(self):
        scenes = split_scenes("場所:\n場所: B", ["場所:"])
        self.assertEqual(scenes, ["場所:", "場所: B"])

    # 空の文字列は場面を一つも返さない（境界）。
    def test_empty_text_gives_no_scenes(self):
        self.assertEqual(split_scenes("", ["場所:"]), [])
        self.assertEqual(split_scenes("", []), [])

    # 目印の語の前後の空白は除いて比べる。
    def test_marker_whitespace_stripped(self):
        scenes = split_scenes("前\n夜\n本文", [" 夜 "])
        self.assertEqual(scenes, ["前", "夜\n本文"])

    # タプルの目印も受け付ける。
    def test_tuple_markers_accepted(self):
        scenes = split_scenes(SCRIPT, ("場所:", "夜"))
        self.assertEqual(len(scenes), 3)

    # text が文字列でない時は ValueError。
    def test_text_not_str_rejected(self):
        with self.assertRaises(ValueError):
            split_scenes(None, ["場所:"])
        with self.assertRaises(ValueError):
            split_scenes(123, ["場所:"])

    # markers が文字列のまま渡された時は ValueError（一文字ずつ扱われるのを防ぐ）。
    def test_markers_as_str_rejected(self):
        with self.assertRaises(ValueError):
            split_scenes(SCRIPT, "夜")

    # markers が None など列でない時は ValueError。
    def test_markers_not_sequence_rejected(self):
        with self.assertRaises(ValueError):
            split_scenes(SCRIPT, None)

    # 目印の要素が文字列でない時は ValueError。
    def test_marker_not_str_rejected(self):
        with self.assertRaises(ValueError):
            split_scenes(SCRIPT, ["場所:", 1])

    # 空の目印（空白だけを含む）は全ての行に当たるので ValueError。
    def test_empty_marker_rejected(self):
        with self.assertRaises(ValueError):
            split_scenes(SCRIPT, [""])
        with self.assertRaises(ValueError):
            split_scenes(SCRIPT, ["  "])


if __name__ == "__main__":
    unittest.main()
