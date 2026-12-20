# 画像生成の指示文の整形（image_prompt_build.build_image_prompt）の試験。
# 正常系、省略、空の主題、寸法の不正、決定性を確かめる。
# {"責務":{"test_image_prompt_build":"build_image_prompt の戻り値と例外を、入力の種類ごとに確かめる"},
#  "処理":["正常な入力で期待する文字列になることを確かめる","省略した項目で行が出ないことを確かめる","空の主題・寸法の不正を ValueError にすることを確かめる","同じ入力で同じ文字列になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import image_prompt_build  # noqa: E402
from image_prompt_build import build_image_prompt  # noqa: E402


# ImagePromptBuildTest
# {"責務":"指示文の整形の正常系・省略・不正入力・決定性を検査する","処理":"各テストが入力を組み、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_image_prompt_build -q。"}
class ImagePromptBuildTest(unittest.TestCase):

    # 主題・画風・寸法が全部ある時、三つの行がこの順で一行に並ぶことを確かめる。
    def test_all_parts(self):
        got = build_image_prompt("富士山", style="写真風", size=(1024, 768))
        self.assertEqual(got, "富士山。画風: 写真風。寸法: 幅1024px × 高さ768px。")

    # 画風と寸法を省いた時、主題の行だけが出ることを確かめる。
    def test_subject_only(self):
        self.assertEqual(build_image_prompt("猫"), "猫。")

    # 画風だけ、寸法だけを指定した時、それぞれの行だけが出ることを確かめる。
    def test_optional_parts_alone(self):
        self.assertEqual(build_image_prompt("猫", style="イラスト"), "猫。画風: イラスト。")
        self.assertEqual(build_image_prompt("猫", size=[64, 64]), "猫。寸法: 幅64px × 高さ64px。")

    # None を明示した時は省略と同じ結果になることを確かめる。
    def test_explicit_none_equals_omitted(self):
        self.assertEqual(
            build_image_prompt("猫", style=None, size=None),
            build_image_prompt("猫"),
        )

    # 主題の前後の空白や、途中の改行と連続する空白が一つの空白にまとまることを確かめる。
    def test_subject_whitespace_is_normalized(self):
        self.assertEqual(build_image_prompt("  朝の\n  海岸  "), "朝の 海岸。")

    # 主題が空・空白だけ・文字列でない時に ValueError になることを確かめる。
    def test_empty_or_bad_subject_raises(self):
        for subject in ["", "   ", "\n\t", None, 1, ["猫"]]:
            with self.subTest(subject=subject):
                with self.assertRaises(ValueError):
                    build_image_prompt(subject)

    # 画風が空白だけ、または文字列でない時に ValueError になることを確かめる。
    def test_bad_style_raises(self):
        for style in ["", "  ", 0, ["図"]]:
            with self.subTest(style=style):
                with self.assertRaises(ValueError):
                    build_image_prompt("猫", style=style)

    # 寸法の型や値が誤っている時（組でない・長さ違い・int でない・bool・0 以下）に ValueError になることを確かめる。
    def test_bad_size_raises(self):
        bad_sizes = [
            (0, 10),
            (10, 0),
            (-1, 10),
            (10, -5),
            (10,),
            (10, 20, 30),
            (10.0, 20),
            (10, "20"),
            (True, 10),
            (10, False),
            "1024x768",
            5,
            {"w": 1, "h": 1},
        ]
        for size in bad_sizes:
            with self.subTest(size=size):
                with self.assertRaises(ValueError):
                    build_image_prompt("猫", size=size)

    # 同じ入力を何度呼んでも、同じ文字列になることを確かめる。
    def test_deterministic(self):
        args = ("海辺の町", "油絵風", (800, 600))
        first = build_image_prompt(*args)
        for _ in range(5):
            self.assertEqual(build_image_prompt(*args), first)

    # 省略された画風と寸法の部品が None を返し、行を出さない入力になることを確かめる。
    def test_default_arguments_are_none(self):
        self.assertIsNone(image_prompt_build._check_style(None))
        self.assertIsNone(image_prompt_build._check_size(None))


if __name__ == "__main__":
    unittest.main()
