# neo_chat_search_hit_text（U9187）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"会話検索の件数と語から説明文を作ること、型・範囲・空の語の拒否を試験する"}}
import unittest

from neo_chat_search_hit_text import chat_search_hit_text


class ChatSearchHitTextTest(unittest.TestCase):
    # {"責務":{"ChatSearchHitTextTest":"chat_search_hit_text の文面と拒否する入力を試験する"}}

    # 試験名: 1 件以上なら件数を入れた文になる
    def test_hit_count_text(self):
        self.assertEqual(chat_search_hit_text(3, "猫"), "「猫」は 3 件")

    # 試験名: 0 件と 1 件の境界で文面が切り替わる
    def test_zero_and_one_boundary(self):
        self.assertEqual(chat_search_hit_text(0, "猫"), "「猫」は見つからない")
        self.assertEqual(chat_search_hit_text(1, "猫"), "「猫」は 1 件")

    # 試験名: bool・非 str の引数は型エラーになる
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            chat_search_hit_text(True, "猫")
        with self.assertRaises(TypeError):
            chat_search_hit_text(1.0, "猫")
        with self.assertRaises(TypeError):
            chat_search_hit_text(1, None)

    # 試験名: 負の件数と空の語は値エラーになる
    def test_value_errors(self):
        with self.assertRaises(ValueError):
            chat_search_hit_text(-1, "猫")
        with self.assertRaises(ValueError):
            chat_search_hit_text(0, "")
        with self.assertRaises(ValueError):
            chat_search_hit_text(0, "   ")


if __name__ == "__main__":
    unittest.main()
