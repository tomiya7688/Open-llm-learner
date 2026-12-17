# tah_layer_pattern の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"層の配置の解析と既定の配置の作成を、正常・境界・不正の入力で試験する"}}
import unittest

from tah_layer_pattern import default_pattern, parse_pattern


class ParsePatternTest(unittest.TestCase):
    # {"責務":{"ParsePatternTest":"parse_pattern の正常・境界・不正な入力を試験する"}}

    # 正常な例: 空白で区切られた配置を層の一覧に直し、要約も正しい
    def test_normal_pattern_is_parsed(self):
        result = parse_pattern("MMMW MMMW MMMG")
        self.assertEqual(result["layers"], list("MMMWMMMWMMMG"))
        self.assertEqual(result["count"], 12)
        self.assertTrue(result["has_global"])
        self.assertTrue(result["last_is_global"])

    # 境界: G が無く、最後の層も G でなくても、エラーにせず要約で示す
    def test_pattern_without_global_is_allowed(self):
        result = parse_pattern("MMW")
        self.assertEqual(result["count"], 3)
        self.assertFalse(result["has_global"])
        self.assertFalse(result["last_is_global"])

    # 境界: 層が 1 つだけの G は、G も最後の層も真になる
    def test_single_global_layer(self):
        result = parse_pattern("G")
        self.assertEqual(result["layers"], ["G"])
        self.assertTrue(result["has_global"])
        self.assertTrue(result["last_is_global"])

    # 境界: 空白が連続していても、塊の区切りとして読み飛ばす
    def test_extra_spaces_are_skipped(self):
        self.assertEqual(parse_pattern("  M   W  ")["layers"], ["M", "W"])

    # 不正: M・W・G 以外の文字（小文字を含む）は ValueError
    def test_invalid_character_raises(self):
        with self.assertRaises(ValueError):
            parse_pattern("MMX")
        with self.assertRaises(ValueError):
            parse_pattern("mmmg")

    # 不正: 空の文字列や空白だけは ValueError
    def test_empty_pattern_raises(self):
        with self.assertRaises(ValueError):
            parse_pattern("")
        with self.assertRaises(ValueError):
            parse_pattern("   ")

    # 不正: 文字列でない型は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            parse_pattern(None)
        with self.assertRaises(TypeError):
            parse_pattern(["M", "G"])


class DefaultPatternTest(unittest.TestCase):
    # {"責務":{"DefaultPatternTest":"default_pattern の正常・境界・不正な入力を試験する"}}

    # 正常な例: MMMW の繰り返しで、最後を G にした文字列になる
    def test_normal_default_pattern(self):
        self.assertEqual(default_pattern(4), "MMMG")
        self.assertEqual(default_pattern(8), "MMMW MMMG")

    # 境界: 層が 1 つなら G だけ、層が 5 つなら MMMW の次の層が G
    def test_boundary_sizes(self):
        self.assertEqual(default_pattern(1), "G")
        self.assertEqual(default_pattern(5), "MMMW G")

    # 境界: 作った配置は parse_pattern で読め、最後が G で、層の数が一致する
    def test_result_can_be_parsed(self):
        for n in (1, 3, 4, 7, 12):
            parsed = parse_pattern(default_pattern(n))
            self.assertEqual(parsed["count"], n)
            self.assertTrue(parsed["last_is_global"])

    # 不正: 1 未満の整数は ValueError
    def test_less_than_one_raises(self):
        with self.assertRaises(ValueError):
            default_pattern(0)
        with self.assertRaises(ValueError):
            default_pattern(-2)

    # 不正: 整数でない型（bool・文字列）は TypeError
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            default_pattern(True)
        with self.assertRaises(TypeError):
            default_pattern("3")


if __name__ == "__main__":
    unittest.main()
