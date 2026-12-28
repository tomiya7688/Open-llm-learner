"""script_runner モジュールの試験です。標準ライブラリの unittest を使います。"""

import unittest

from script_runner import (
    MAX_SOURCE_LENGTH,
    RUNNERS,
    NotDetectedRunner,
    RunnerRegistry,
    check_source,
    make_default_registry,
)


class _FakeRunner:
    """run メソッドだけを持つ試験用の実行器です。"""

    def run(self, source, args):
        # 受け取った原文と引数をそのまま返し、呼び出しを確かめられるようにします。
        return {"ok": True, "source": source, "args": args}


class RunnersTableTest(unittest.TestCase):
    """RUNNERS の固定の対応を確かめる試験です。"""

    def test_runners_table_is_fixed(self):
        # 既知の名前と、そのコマンド名・拡張子が固定の対応どおりかを確認します。
        self.assertEqual(RUNNERS, {"luau": ("luau", ".luau"), "ruby": ("ruby", ".rb")})

    def test_max_source_length_is_100000(self):
        # 原文の上限が 100000 文字であることを確認します。
        self.assertEqual(MAX_SOURCE_LENGTH, 100000)


class RunnerRegistryTest(unittest.TestCase):
    """RunnerRegistry の登録と取り出しを確かめる試験です。"""

    def test_register_then_get_returns_same_runner(self):
        # 登録した実行器を名前で取り出すと同じオブジェクトが返ることを確認します。
        registry = RunnerRegistry()
        runner = _FakeRunner()
        registry.register("luau", runner)
        self.assertIs(registry.get("luau"), runner)

    def test_get_unknown_name_returns_none(self):
        # 登録されていない名前では None が返ることを確認します。
        registry = RunnerRegistry()
        self.assertIsNone(registry.get("ruby"))

    def test_register_overwrites_same_name(self):
        # 同じ名前で登録し直すと新しい実行器に置き換わることを確認します。
        registry = RunnerRegistry()
        first = _FakeRunner()
        second = _FakeRunner()
        registry.register("ruby", first)
        registry.register("ruby", second)
        self.assertIs(registry.get("ruby"), second)

    def test_register_rejects_non_string_name(self):
        # 名前が文字列でない時に ValueError になることを確認します。
        registry = RunnerRegistry()
        with self.assertRaises(ValueError):
            registry.register(1, _FakeRunner())

    def test_register_rejects_runner_without_run(self):
        # run メソッドを持たない値の登録が ValueError になることを確認します。
        registry = RunnerRegistry()
        with self.assertRaises(ValueError):
            registry.register("luau", object())

    def test_get_rejects_non_string_name(self):
        # 名前が文字列でない時の取り出しが ValueError になることを確認します。
        registry = RunnerRegistry()
        with self.assertRaises(ValueError):
            registry.get(None)


class NotDetectedRunnerTest(unittest.TestCase):
    """既定の未検出の実行器を確かめる試験です。"""

    def test_run_reports_not_detected_without_running(self):
        # run が ok False と未検出の理由を返し、例外にならないことを確認します。
        result = NotDetectedRunner("luau").run("print(1)", [])
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "未検出: luau が見つかりません")


class DefaultRegistryTest(unittest.TestCase):
    """make_default_registry の既定の対応表を確かめる試験です。"""

    def test_default_registry_has_every_known_name(self):
        # RUNNERS の全ての名前に実行器が登録されていることを確認します。
        registry = make_default_registry()
        for name in RUNNERS:
            self.assertIsInstance(registry.get(name), NotDetectedRunner)

    def test_default_ruby_run_says_not_detected(self):
        # 既定の ruby の実行器が未検出の理由を返すことを確認します。
        registry = make_default_registry()
        result = registry.get("ruby").run("puts 1", [])
        self.assertEqual(result, {"ok": False, "reason": "未検出: ruby が見つかりません"})


class CheckSourceTest(unittest.TestCase):
    """check_source の検査を確かめる試験です。"""

    def test_valid_source_is_ok(self):
        # 既知の名前と正常な原文が ok True で問題が無いことを確認します。
        result = check_source("luau", "print('hi')")
        self.assertEqual(result, {"ok": True, "problems": []})

    def test_unknown_name_is_problem(self):
        # 未知の名前が問題として返ることを確認します。
        result = check_source("python", "print(1)")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("未知の実行器", result["problems"][0])

    def test_empty_source_is_problem(self):
        # 空の原文が問題として返ることを確認します。
        result = check_source("ruby", "")
        self.assertFalse(result["ok"])
        self.assertIn("原文が空です。", result["problems"])

    def test_blank_source_is_problem(self):
        # 空白だけの原文も空として問題になることを確認します。
        result = check_source("ruby", "   \n\t ")
        self.assertFalse(result["ok"])

    def test_source_at_limit_is_ok(self):
        # 上限ちょうどの長さの原文が通ることを確認します。
        result = check_source("luau", "a" * MAX_SOURCE_LENGTH)
        self.assertTrue(result["ok"])

    def test_source_over_limit_is_problem(self):
        # 上限を超える原文が問題として返ることを確認します。
        result = check_source("luau", "a" * (MAX_SOURCE_LENGTH + 1))
        self.assertFalse(result["ok"])
        self.assertTrue(any("長すぎ" in p for p in result["problems"]))

    def test_multiple_problems_are_all_reported(self):
        # 未知の名前と空の原文が同時に起きた時に両方の問題が返ることを確認します。
        result = check_source("perl", "")
        self.assertEqual(len(result["problems"]), 2)

    def test_non_string_name_raises_value_error(self):
        # 名前が文字列でない時に ValueError になることを確認します。
        with self.assertRaises(ValueError):
            check_source(None, "x")

    def test_non_string_source_raises_value_error(self):
        # 原文が文字列でない時に ValueError になることを確認します。
        with self.assertRaises(ValueError):
            check_source("luau", 123)


if __name__ == "__main__":
    unittest.main()
