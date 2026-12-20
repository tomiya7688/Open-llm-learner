"""resume_state_check の単体試験。

正常系、キー欠落、version 違い、step が負、型不正、bool の拒否、引数型エラーを検査する。
標準ライブラリの unittest のみを使う。
"""

import unittest

from resume_state_check import check_resume_state


# 正常な状態の基準値を返す。
def _valid_state() -> dict:
    return {"version": 1, "step": 0, "arch": "transformer", "checkpoint": "ckpt_000.pt"}


class CheckResumeStateTest(unittest.TestCase):
    # 正常な状態は再開してよい。
    def test_valid_state_is_ok(self):
        result = check_resume_state(_valid_state())
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], [])

    # 必須キーが欠けると ok が False になり、そのキー名が errors に入る。
    def test_missing_keys_are_reported(self):
        for key in ("version", "step", "arch", "checkpoint"):
            state = _valid_state()
            del state[key]
            result = check_resume_state(state)
            self.assertFalse(result["ok"], key)
            self.assertTrue(any(key in e for e in result["errors"]), key)

    # version が 1 以外、または欠落なら不正になる。
    def test_wrong_version_is_rejected(self):
        for value in (0, 2, -1):
            state = _valid_state()
            state["version"] = value
            result = check_resume_state(state)
            self.assertFalse(result["ok"], value)
            self.assertTrue(any("version" in e for e in result["errors"]))

    # step が負数なら不正になる。
    def test_negative_step_is_rejected(self):
        state = _valid_state()
        state["step"] = -1
        result = check_resume_state(state)
        self.assertFalse(result["ok"])
        self.assertTrue(any("step" in e for e in result["errors"]))

    # 型が違う値・空文字列は不正になる。
    def test_wrong_types_are_rejected(self):
        cases = [
            ("step", "10"),
            ("step", 1.0),
            ("version", "1"),
            ("arch", 3),
            ("checkpoint", None),
            ("arch", ""),
            ("checkpoint", ""),
        ]
        for key, value in cases:
            state = _valid_state()
            state[key] = value
            result = check_resume_state(state)
            self.assertFalse(result["ok"], (key, value))
            self.assertTrue(any(key in e for e in result["errors"]), (key, value))

    # bool は int として扱わず、version と step の両方で拒否する。
    def test_bool_is_rejected_as_int(self):
        state = _valid_state()
        state["version"] = True
        self.assertFalse(check_resume_state(state)["ok"])

        state = _valid_state()
        state["step"] = False
        self.assertFalse(check_resume_state(state)["ok"])

    # dict 以外を渡すと ValueError になる。
    def test_non_dict_raises_value_error(self):
        for bad in (None, [], "state", 1):
            with self.assertRaises(ValueError):
                check_resume_state(bad)

    # 複数の問題があれば、すべて errors に入る。
    def test_multiple_problems_are_all_listed(self):
        result = check_resume_state({"version": 9, "step": -5})
        self.assertFalse(result["ok"])
        self.assertGreaterEqual(len(result["errors"]), 3)

    # 引数の dict は変更されない。
    def test_input_is_not_mutated(self):
        state = {"version": 2, "step": -1}
        check_resume_state(state)
        self.assertEqual(state, {"version": 2, "step": -1})


if __name__ == "__main__":
    unittest.main()
