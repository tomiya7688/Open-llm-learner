# neo_train_resume_state_label（U9413）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_train_resume_state_label import neo_train_resume_state_label


class NeoTrainResumeStateLabelTest(unittest.TestCase):
    # fresh・resumed・finished を表示名に変え、型違いと定義外の値を拒否することを試験する

    # 試験名: 3 つの状態がそれぞれの表示名になる
    def test_known_states_have_labels(self):
        self.assertEqual(neo_train_resume_state_label("fresh"), "新規開始")
        self.assertEqual(neo_train_resume_state_label("resumed"), "途中から再開")
        self.assertEqual(neo_train_resume_state_label("finished"), "完了済み")

    # 試験名: 定義にない文字列は ValueError
    def test_unknown_state_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_train_resume_state_label("paused")

    # 試験名: 文字列以外は TypeError
    def test_non_string_raises_type_error(self):
        for value in (None, 1, True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_train_resume_state_label(value)


if __name__ == "__main__":
    unittest.main()
