# dedupe_image_filename（N03）の試験。正常系・境界・不正入力を確かめる。

import unittest

from image_filename_dedupe import dedupe_image_filename


class DedupeImageFilenameTest(unittest.TestCase):
    # 空いていれば base.ext をそのまま返す
    def test_returns_plain_name_when_free(self):
        self.assertEqual(dedupe_image_filename([], "cat", ".png"), "cat.png")

    # 関係のない名前だけなら、そのまま返す
    def test_unrelated_names_do_not_block(self):
        self.assertEqual(dedupe_image_filename(["dog.png", "cat.jpg"], "cat", ".png"), "cat.png")

    # 基本の名前が塞がっていれば base-2.ext を返す
    def test_second_name_when_first_taken(self):
        self.assertEqual(dedupe_image_filename(["cat.png"], "cat", ".png"), "cat-2.png")

    # 2 が塞がっていれば 3 を返す（最初の空きを選ぶ）
    def test_skips_taken_numbers(self):
        existing = ["cat.png", "cat-2.png"]
        self.assertEqual(dedupe_image_filename(existing, "cat", ".png"), "cat-3.png")

    # 途中に穴があれば、穴の番号を使う
    def test_fills_gap(self):
        existing = ["cat.png", "cat-2.png", "cat-4.png"]
        self.assertEqual(dedupe_image_filename(existing, "cat", ".png"), "cat-3.png")

    # 拡張子が違う同じ基の名前は重ならない
    def test_different_ext_does_not_collide(self):
        self.assertEqual(dedupe_image_filename(["cat.jpg"], "cat", ".png"), "cat.png")

    # 比較は完全一致（cat.png.bak や cat-2.png.bak は塞がない）
    def test_exact_match_only(self):
        existing = ["cat.png.bak", "cat-2.png.bak"]
        self.assertEqual(dedupe_image_filename(existing, "cat", ".png"), "cat.png")

    # 大文字と小文字は別の名前として扱う（完全一致の方針）
    def test_case_sensitive(self):
        self.assertEqual(dedupe_image_filename(["Cat.png"], "cat", ".png"), "cat.png")

    # 既存の一覧は変更しない
    def test_existing_list_not_mutated(self):
        existing = ["cat.png"]
        dedupe_image_filename(existing, "cat", ".png")
        self.assertEqual(existing, ["cat.png"])

    # 一覧が tuple や set でも同じ結果になる
    def test_accepts_tuple_and_set(self):
        self.assertEqual(dedupe_image_filename(("cat.png",), "cat", ".png"), "cat-2.png")
        self.assertEqual(dedupe_image_filename({"cat.png"}, "cat", ".png"), "cat-2.png")

    # 基の名前に数字や記号（- _ など）が含まれても正しく動く
    def test_base_with_digits_and_symbols(self):
        # img_01.webp は空いているので、そのまま返る
        existing = ["img_01-2.webp"]
        self.assertEqual(dedupe_image_filename(existing, "img_01", ".webp"), "img_01.webp")
        # img_01.webp が塞がれば、img_01-2.webp は塞がっているので -3 を返す
        existing = ["img_01.webp", "img_01-2.webp"]
        self.assertEqual(dedupe_image_filename(existing, "img_01", ".webp"), "img_01-3.webp")

    # 拡張子が英数字だけなら長くても受け付ける
    def test_long_alnum_ext_accepted(self):
        self.assertEqual(dedupe_image_filename([], "a", ".webp2"), "a.webp2")

    # 空の base は ValueError
    def test_empty_base_rejected(self):
        with self.assertRaises(ValueError):
            dedupe_image_filename([], "", ".png")

    # / を含む base は ValueError
    def test_slash_in_base_rejected(self):
        with self.assertRaises(ValueError):
            dedupe_image_filename([], "a/b", ".png")

    # \ を含む base は ValueError
    def test_backslash_in_base_rejected(self):
        with self.assertRaises(ValueError):
            dedupe_image_filename([], "a\\b", ".png")

    # 拡張子が . で始まらなければ ValueError
    def test_ext_without_dot_rejected(self):
        with self.assertRaises(ValueError):
            dedupe_image_filename([], "cat", "png")

    # 拡張子が . だけ、または空なら ValueError
    def test_ext_dot_only_or_empty_rejected(self):
        with self.assertRaises(ValueError):
            dedupe_image_filename([], "cat", ".")
        with self.assertRaises(ValueError):
            dedupe_image_filename([], "cat", "")

    # 拡張子に英数字以外（記号や空白、さらなる . ）があれば ValueError
    def test_ext_with_non_alnum_rejected(self):
        for ext in [".p-g", ".png ", ".a.b", ".日本", "./x", ".p_g"]:
            with self.subTest(ext=ext):
                with self.assertRaises(ValueError):
                    dedupe_image_filename([], "cat", ext)

    # base が文字列でなければ TypeError
    def test_non_str_base_rejected(self):
        with self.assertRaises(TypeError):
            dedupe_image_filename([], None, ".png")

    # ext が文字列でなければ TypeError
    def test_non_str_ext_rejected(self):
        with self.assertRaises(TypeError):
            dedupe_image_filename([], "cat", 1)

    # existing が文字列の列でなければ TypeError
    def test_non_str_existing_rejected(self):
        with self.assertRaises(TypeError):
            dedupe_image_filename(["cat.png", 3], "cat", ".png")
        with self.assertRaises(TypeError):
            dedupe_image_filename("cat.png", "cat", ".png")


if __name__ == "__main__":
    unittest.main()
