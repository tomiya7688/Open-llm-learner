# 小テスト（穴埋め）の試験（U1915）。同じ seed の再現、count の上限、答えと空欄の一致、空の入力、二文字未満の語だけの文を確かめる。
# {"責務":{"module":"quiz_gen.make_blanks の振る舞いを unittest で確かめる"},
#  "処理":["同じ seed で同じ結果になることを確かめる","count の上限を確かめる","答えが問題文の空欄に一致することを確かめる","空の入力と二文字未満の語だけの文で空の一覧になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import unittest

import quiz_gen

SENTENCES = [
    "猫が 好きな 食べ物 は 魚 です",
    "東京 から 大阪 まで 新幹線 で 移動 する",
    "a b c d",
]


# {"責務":{"QuizGenTest":"make_blanks の試験の組。各試験は独立に動く"},"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
class QuizGenTest(unittest.TestCase):

    # {"責務":{"test_same_seed_same_result":"同じ seed と入力なら、何度呼んでも同じ結果になることを確かめる"},"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_same_seed_same_result(self):
        a = quiz_gen.make_blanks(SENTENCES, 7, 3)
        b = quiz_gen.make_blanks(SENTENCES, 7, 3)
        self.assertEqual(a, b)
        self.assertEqual(len(a), 3)

    # {"責務":{"test_count_is_upper_limit":"作る問題の数が count を超えず、候補より多い時は候補の数で止まることを確かめる"},"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_count_is_upper_limit(self):
        for count in (1, 2, 5):
            quiz = quiz_gen.make_blanks(SENTENCES, 1, count)
            self.assertLessEqual(len(quiz), count)
        # 候補の総数（二文字以上の語）より多く頼んでも、それ以上は作らない
        total = len(quiz_gen._candidates(SENTENCES))
        self.assertEqual(len(quiz_gen.make_blanks(SENTENCES, 1, 1000)), total)
        # 上限が 0 以下なら空の一覧
        self.assertEqual(quiz_gen.make_blanks(SENTENCES, 1, 0), [])

    # {"責務":{"test_answer_matches_blank":"問題文の空欄に答えを入れると、元の文のどれかに一致することを確かめる"},"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_answer_matches_blank(self):
        quiz = quiz_gen.make_blanks(SENTENCES, 42, 10)
        self.assertTrue(quiz)
        for item in quiz:
            self.assertEqual(item["question"].count(quiz_gen.BLANK), 1)
            self.assertGreaterEqual(len(item["answer"]), quiz_gen.MIN_WORD_LEN)
            restored = item["question"].replace(quiz_gen.BLANK, item["answer"])
            self.assertIn(restored, SENTENCES)

    # {"責務":{"test_empty_input":"文の一覧が空、または上限が 0 の時に空の一覧になることを確かめる"},"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_empty_input(self):
        self.assertEqual(quiz_gen.make_blanks([], 1, 3), [])
        self.assertEqual(quiz_gen.make_blanks([], 1, 0), [])

    # {"責務":{"test_only_short_words":"二文字未満の語しか無い文では問題が作られず、空の一覧になることを確かめる"},"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_only_short_words(self):
        self.assertEqual(quiz_gen.make_blanks(["a b c", "x y"], 1, 5), [])
        # 二文字未満の語と二文字以上の語が混ざる時は、二文字以上の語だけが答えになる
        quiz = quiz_gen.make_blanks(["a bb c"], 1, 5)
        self.assertEqual(quiz, [{"question": "a " + quiz_gen.BLANK + " c", "answer": "bb"}])

    # {"責務":{"test_non_string_sentence_is_rejected":"文字列でない要素を渡すと TypeError になることを確かめる"},"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_non_string_sentence_is_rejected(self):
        with self.assertRaises(TypeError):
            quiz_gen.make_blanks(["ok text", 3], 1, 1)


if __name__ == "__main__":
    unittest.main()
