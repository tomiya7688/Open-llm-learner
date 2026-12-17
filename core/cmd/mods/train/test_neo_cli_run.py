# neo_cli_run の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。
# neo_plan_pipeline は偽のモジュールに差し替えて試験する（実ファイルは読まない）。

import sys
import types
import unittest
from unittest import mock

from neo_cli_run import run_from_args

# 呼ばれた引数を記録する偽の run_plan を持つモジュールを作る
_CALLS = []


def _fake_run_plan(**kwargs) -> dict:
    _CALLS.append(kwargs)
    return {"ok": True}


def _fake_module() -> types.ModuleType:
    module = types.ModuleType("neo_plan_pipeline")
    module.run_plan = _fake_run_plan
    return module


# {"責務":{"RunFromArgsTest":"run_from_args の設定の作り方、固定の入力、引数の不正、モジュール欠落を確かめる"},
#  "処理":["空の引数で既定値の設定と固定の入力が run_plan に渡ることを確かめる","指定した引数が設定に入ることを確かめる","不正な引数・型・モジュール欠落を確かめる"]}
class RunFromArgsTest(unittest.TestCase):
    # 各試験の前に記録を空にし、偽のモジュールを差し込む
    def setUp(self):
        _CALLS.clear()
        patcher = mock.patch.dict(sys.modules, {"neo_plan_pipeline": _fake_module()})
        patcher.start()
        self.addCleanup(patcher.stop)

    # 正常: 空の引数なら既定値の設定と固定の入力で run_plan が呼ばれ、その戻り値を返す
    def test_empty_argv_uses_defaults(self):
        result = run_from_args([])
        self.assertEqual(result, {"ok": True})
        call = _CALLS[0]
        self.assertEqual(call["config"]["tier"], "cpu_only")
        self.assertEqual(call["config"]["cpu_count"], 4)
        self.assertEqual(call["layer_bytes"], [1000, 1000])
        self.assertEqual(call["vram_bytes"], 10**9)
        self.assertEqual(call["ram_bytes"], 10**9)
        self.assertEqual(call["use_sequence"], [0, 1, 0])
        self.assertEqual(call["vram_slots"], 1)
        self.assertEqual(call["windows"], [(0, 0, 23, 59)])
        self.assertEqual(call["step_seconds"], 1.0)

    # 正常: 指定した引数が設定に入る
    def test_given_args_reach_config(self):
        run_from_args(["--tier", "gpu_low", "--cpu-count", "8"])
        self.assertEqual(_CALLS[0]["config"]["tier"], "gpu_low")
        self.assertEqual(_CALLS[0]["config"]["cpu_count"], 8)

    # 正常: 呼び出しごとに固定の入力は新しく作られ、前の呼び出しの変更の影響を受けない
    def test_inputs_are_fresh_each_call(self):
        run_from_args([])
        _CALLS[0]["layer_bytes"].append(999)
        run_from_args([])
        self.assertEqual(_CALLS[1]["layer_bytes"], [1000, 1000])

    # 不正: argv が文字列のリストでなければ TypeError
    def test_non_str_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_from_args("--tier gpu_low")
        with self.assertRaises(TypeError):
            run_from_args([1, 2])

    # 不正: 未知の引数は ValueError
    def test_unknown_arg_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_from_args(["--bogus", "1"])

    # 不正: 整数の引数が 0 以下なら ValueError
    def test_zero_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_from_args(["--cpu-count", "0"])

    # 不正: 文字列の引数が空なら ValueError
    def test_empty_tier_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_from_args(["--tier", ""])

    # 不正: neo_plan_pipeline が無い時は ImportError
    def test_missing_pipeline_raises_import_error(self):
        with mock.patch.dict(sys.modules, {"neo_plan_pipeline": None}):
            with self.assertRaises(ImportError):
                run_from_args([])


if __name__ == "__main__":
    unittest.main()
