# neo_train_resume_state_check（U9414）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_train_resume_state_check import neo_train_resume_state_check


class NeoTrainResumeStateCheckTest(unittest.TestCase):
    # fresh・resumed・finished は ok、それ以外は problems に入ることを試験する

    # 試験名: 3 つの状態は ok
    def test_known_states_are_ok(self):
        for state in ("fresh", "resumed", "finished"):
            with self.subTest(state=state):
                self.assertEqual(neo_train_resume_state_check(state), {"ok": True, "problems": []})

    # 試験名: 定義にない文字列は ok が false で problems に 1 件入る
    def test_unknown_state_adds_problem(self):
        result = neo_train_resume_state_check("paused")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: 文字列以外は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_train_resume_state_check(None)
        with self.assertRaises(TypeError):
            neo_train_resume_state_check(True)


if __name__ == "__main__":
    unittest.main()
