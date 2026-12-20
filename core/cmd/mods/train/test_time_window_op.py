# 推論時学習の上限の検査の op（utility_time_window_check・H05）の試験。
# 許可の場合、拒否の場合（範囲外）、不正入力（型の誤り）、op の呼び出し（OPS と trainer.OPS の登録）を確かめる。
# {"責務":{"test_time_window_op":"time_train_limits の判定を op として呼んだ時の許可・拒否・不正入力を試験する"},
#  "処理":["許可される要求で (steps, lr) を含む結果が返ることを確かめる","範囲外の要求が trainer.InputError になることを確かめる","型が誤った要求を一件ずつ渡し、trainer.InputError になることを確かめる","OPS の名前と trainer.OPS への登録を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops9  # noqa: E402
import serve_main  # noqa: E402
import time_train_limits  # noqa: E402
import trainer  # noqa: E402

# op の名前
NAME = "utility_time_window_check"


# TimeWindowOpTest
# {"責務":"op の許可・拒否・不正入力・呼び出しを検査する","処理":"各テストが要求を組み、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_time_window_op -q。"}
class TimeWindowOpTest(unittest.TestCase):

    # 許可される要求は ok と、受け取った steps・lr を含む辞書で返ることを確かめる。
    def test_allowed_request_returns_ok(self):
        result = assist_ops9.utility_time_window_check_op({"steps": 10, "lr": 1e-3})
        self.assertEqual(result, {"ok": True, "steps": 10, "lr": 1e-3})
        # 部品の判定と同じ結果になることも確かめる
        self.assertEqual(time_train_limits.check_limits(10, 1e-3), (10, 1e-3))

    # 上限は省けば既定値（64 と 1e-2）になり、境界の値は許可されることを確かめる。
    def test_default_limits_and_boundaries(self):
        self.assertEqual(
            assist_ops9.utility_time_window_check_op({"steps": 64, "lr": 1e-2}),
            {"ok": True, "steps": 64, "lr": 1e-2},
        )
        self.assertEqual(
            assist_ops9.utility_time_window_check_op({"steps": 0, "lr": 1e-5}),
            {"ok": True, "steps": 0, "lr": 1e-5},
        )

    # 指定した上限（max_steps・max_lr）を使い、その範囲内なら許可されることを確かめる。
    def test_explicit_limits_are_used(self):
        result = assist_ops9.utility_time_window_check_op(
            {"steps": 100, "lr": 0.5, "max_steps": 200, "max_lr": 1.0}
        )
        self.assertEqual(result, {"ok": True, "steps": 100, "lr": 0.5})

    # 範囲外（steps が上限超え・負、lr が 0 以下・上限超え）は拒否され、trainer.InputError になることを確かめる。
    def test_out_of_range_is_refused(self):
        refused = [
            {"steps": 65, "lr": 1e-3},
            {"steps": -1, "lr": 1e-3},
            {"steps": 10, "lr": 0},
            {"steps": 10, "lr": -1e-3},
            {"steps": 10, "lr": 1.5},
            {"steps": 10, "lr": 1e-3, "max_steps": 5},
            {"steps": 10, "lr": 1e-3, "max_lr": 1e-4},
        ]
        for req in refused:
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    assist_ops9.utility_time_window_check_op(req)

    # 型が誤った要求（steps が整数でない・bool、lr が数でない、上限の型が誤り、項目が無い）は trainer.InputError になることを確かめる。
    def test_bad_types_are_rejected(self):
        bad_requests = [
            {"steps": 1.5, "lr": 1e-3},
            {"steps": True, "lr": 1e-3},
            {"steps": "10", "lr": 1e-3},
            {"steps": 10, "lr": "0.001"},
            {"steps": 10, "lr": True},
            {"steps": 10, "lr": 1e-3, "max_steps": "64"},
            {"steps": 10, "lr": 1e-3, "max_lr": None},
            {"lr": 1e-3},
            {"steps": 10},
        ]
        for req in bad_requests:
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    assist_ops9.utility_time_window_check_op(req)

    # 名前が OPS と trainer.OPS の両方にあり、serve_main の登録の形（setdefault）で呼べること、許可リストにも入っていることを確かめる。
    def test_op_is_allowed_and_callable_through_registry(self):
        self.assertIn(NAME, assist_ops9.OPS)
        self.assertIn(NAME, serve_main.LEARN_OPS)
        trainer.OPS.setdefault(NAME, assist_ops9.OPS[NAME])
        self.assertIs(trainer.OPS[NAME], assist_ops9.OPS[NAME])
        result = trainer.OPS[NAME]({"steps": 1, "lr": 1e-4})
        self.assertEqual(result, {"ok": True, "steps": 1, "lr": 1e-4})


if __name__ == "__main__":
    unittest.main()
