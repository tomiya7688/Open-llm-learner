# sign_gloss（U2106）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"test_sign_gloss":"対応表の語順、未対応語の報告、空文字、対応表の件数の上限、型の拒否を確かめる"},
#  "処理":["基本の語順と挨拶・数詞を確かめる","動詞の文末移動を確かめる","未対応語の位置と全部未対応の場合を確かめる","文末記号で文節を分けることを確かめる","対応表の件数と型の拒否を確かめる"],
#  "引数":{},"戻り値":{"型":"なし（モジュール）"},"副作用":{},"エラー":{},"補足":["実行: cd core/cmd/mods/train && python3 -m unittest test_sign_gloss -q"]}
import unittest

from sign_gloss import VOCABULARY, to_gloss


# {"責務":{"SignGlossTest":"to_gloss の語順・未対応語・境界条件を試験する"},
#  "処理":["各試験メソッドで to_gloss を呼び、期待値と比べる"],
#  "フィールド":{},"副作用":{},"エラー":{},"補足":[]}
class SignGlossTest(unittest.TestCase):

    # {"責務":{"test_basic_word_order":"主語・目的語・動詞の並びで、動詞が文末に来ることを確かめる"},
    #  "処理":["助詞を含む文を変換する","期待する語順と比べる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{},"補足":[]}
    def test_basic_word_order(self):
        # 「私は見ます」は ME SEE になる（助詞は読み飛ばす）
        result = to_gloss("私は見ます")
        self.assertEqual(result["gloss"], "ME SEE")
        self.assertEqual(result["unknown"], [])

    # {"責務":{"test_verb_moves_to_end":"動詞が文中にあっても文節の末尾へ移ることを確かめる"},
    #  "処理":["動詞が先頭に来る文を変換する","動詞が最後になることを比べる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{},"補足":[]}
    def test_verb_moves_to_end(self):
        self.assertEqual(to_gloss("食べる私")["gloss"], "ME EAT")

    # {"責務":{"test_greeting_and_numerals":"挨拶と数詞が一語ずつ対応することを確かめる"},
    #  "処理":["挨拶を変換する","数詞を並べて変換する"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{},"補足":[]}
    def test_greeting_and_numerals(self):
        self.assertEqual(to_gloss("こんにちは")["gloss"], "HELLO")
        self.assertEqual(to_gloss("一二三")["gloss"], "ONE TWO THREE")

    # {"責務":{"test_unknown_words_are_reported_with_position":"未対応語が gloss から除かれ、位置付きで報告されることを確かめる"},
    #  "処理":["未対応語を含む文を変換する","gloss と unknown の内容を比べる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{},"補足":[]}
    def test_unknown_words_are_reported_with_position(self):
        # 「猫」は位置 2 にある未対応語
        result = to_gloss("私は猫を見ます")
        self.assertEqual(result["gloss"], "ME SEE")
        self.assertEqual(result["unknown"], [{"word": "猫", "start": 2}])

    # {"責務":{"test_all_unknown_gives_empty_gloss":"全部が未対応なら gloss が空文字になることを確かめる"},
    #  "処理":["対応表に無い語だけの文を変換する","gloss が空で unknown に入ることを比べる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{},"補足":[]}
    def test_all_unknown_gives_empty_gloss(self):
        result = to_gloss("猫犬")
        self.assertEqual(result["gloss"], "")
        self.assertEqual(result["unknown"], [{"word": "猫犬", "start": 0}])

    # {"責務":{"test_empty_text":"空文字は空のガロスと空の未対応語一覧になることを確かめる"},
    #  "処理":["空文字を変換する","空の結果を比べる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{},"補足":[]}
    def test_empty_text(self):
        self.assertEqual(to_gloss(""), {"gloss": "", "unknown": []})

    # {"責務":{"test_sentence_end_splits_clauses":"文末記号で文節が分かれ、動詞が各文節の末尾に来ることを確かめる"},
    #  "処理":["二つの文を含む文字列を変換する","文節ごとの語順を比べる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{},"補足":[]}
    def test_sentence_end_splits_clauses(self):
        self.assertEqual(to_gloss("見ます。話します")["gloss"], "SEE / TALK")

    # {"責務":{"test_vocabulary_size_limit":"対応表が 20 語以内であることを確かめる"},
    #  "処理":["対応表の件数を数える","上限 20 と比べる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{},"補足":[]}
    def test_vocabulary_size_limit(self):
        self.assertLessEqual(len(VOCABULARY), 20)

    # {"責務":{"test_non_string_is_rejected":"文字列以外の入力を TypeError で拒否することを確かめる"},
    #  "処理":["数値を渡して例外になることを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{},"エラー":{"TypeError":"期待する例外"},"補足":[]}
    def test_non_string_is_rejected(self):
        with self.assertRaises(TypeError):
            to_gloss(12)


if __name__ == "__main__":
    unittest.main()
