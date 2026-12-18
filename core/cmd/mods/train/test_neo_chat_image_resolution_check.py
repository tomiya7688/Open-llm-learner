# neo_chat_image_resolution_check（U9312）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"neo_chat_image_resolution_check の範囲判定と型違いの拒否を試験する"}
import unittest

from neo_chat_image_resolution_check import neo_chat_image_resolution_check


class NeoChatImageResolutionCheckTest(unittest.TestCase):
    # {"責務":{"NeoChatImageResolutionCheckTest":"範囲内外の判定と型・bool の拒否を試験する"}}

    # 試験名: 1 と 8192 の境界は ok になる
    def test_bounds_are_ok(self):
        self.assertEqual(neo_chat_image_resolution_check(1, 8192), {"ok": True, "problems": []})

    # 試験名: 範囲外は problems に入る
    def test_out_of_range_reports_problems(self):
        result = neo_chat_image_resolution_check(0, 8193)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 試験名: bool は int として扱わず型エラーにする
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_resolution_check(True, 10)


if __name__ == "__main__":
    unittest.main()
