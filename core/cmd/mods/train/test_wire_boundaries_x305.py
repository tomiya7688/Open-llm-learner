# 整数スロットの最小値（許容される下限）の境界を、wire の run で確かめる単体試験（unittest）。
# 各 wire について、下限そのものは dict を返し、下限の一つ下は ValueError になることを確かめる。
# {"責務":{"module":"12 個の wire の run に対して、整数スロットの下限の境界を確かめる"},
#  "処理":["下限の値で run を呼び、戻り値が dict であることを確かめる","下限の一つ下の値で run を呼び、ValueError になることを確かめる","下限は各 wire の neo 判定側の検査（0 以上・1 以上）から読んだ値を使う"],
#  "引数":{"なし":"unittest の実行から呼ばれる"},
#  "戻り値":{"型":"なし","内容":"unittest の結果を標準出力に出す"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from wire_agent_done_ratio_check import run as run_done_ratio
from wire_agent_handoff_limit_check import run as run_handoff_limit
from wire_agent_log_size_check import run as run_log_size
from wire_agent_memory_check import run as run_memory
from wire_agent_memory_limit_check import run as run_memory_limit
from wire_agent_resume_check import run as run_resume
from wire_agent_retry_check import run as run_retry
from wire_agent_step_check import run as run_step
from wire_agent_step_limit_check import run as run_step_limit
from wire_agent_tool_arg_count_check import run as run_tool_arg_count
from wire_agent_tool_count_check import run as run_tool_count
from wire_batch_mem_check import run as run_batch_mem


class WireBoundaryX305Test(unittest.TestCase):

    # {"責務":"agent_done_ratio_check の total（下限 1）の境界を確かめる","処理":["total=1 で dict を返すことを確かめる","total=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_done_ratio_check_total_boundary(self):
        # 下限 total=1 は判定結果の dict を返す
        self.assertIsInstance(run_done_ratio({"done": 0, "total": 1}), dict)
        # 下限の一つ下 total=0 は ValueError
        with self.assertRaises(ValueError):
            run_done_ratio({"done": 0, "total": 0})

    # {"責務":"agent_handoff_limit_check の limit（下限 1）の境界を確かめる","処理":["limit=1 で dict を返すことを確かめる","limit=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_handoff_limit_check_limit_boundary(self):
        self.assertIsInstance(run_handoff_limit({"length": 0, "limit": 1}), dict)
        with self.assertRaises(ValueError):
            run_handoff_limit({"length": 0, "limit": 0})

    # {"責務":"agent_log_size_check の limit（下限 1）の境界を確かめる","処理":["limit=1 で dict を返すことを確かめる","limit=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_log_size_check_limit_boundary(self):
        self.assertIsInstance(run_log_size({"lines": 0, "limit": 1}), dict)
        with self.assertRaises(ValueError):
            run_log_size({"lines": 0, "limit": 0})

    # {"責務":"agent_memory_check の limit（下限 1）の境界を確かめる","処理":["limit=1 で dict を返すことを確かめる","limit=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_memory_check_limit_boundary(self):
        self.assertIsInstance(run_memory({"count": 0, "limit": 1}), dict)
        with self.assertRaises(ValueError):
            run_memory({"count": 0, "limit": 0})

    # {"責務":"agent_memory_limit_check の limit（下限 1）の境界を確かめる","処理":["limit=1 で dict を返すことを確かめる","limit=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_memory_limit_check_limit_boundary(self):
        self.assertIsInstance(run_memory_limit({"count": 0, "limit": 1}), dict)
        with self.assertRaises(ValueError):
            run_memory_limit({"count": 0, "limit": 0})

    # {"責務":"agent_resume_check の total（下限 0）の境界を確かめる","処理":["total=0 で dict を返すことを確かめる","total=-1 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_resume_check_total_boundary(self):
        self.assertIsInstance(run_resume({"stage": 0, "total": 0}), dict)
        with self.assertRaises(ValueError):
            run_resume({"stage": 0, "total": -1})

    # {"責務":"agent_retry_check の limit（下限 0）の境界を確かめる","処理":["limit=0 で dict を返すことを確かめる","limit=-1 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_retry_check_limit_boundary(self):
        self.assertIsInstance(run_retry({"count": 0, "limit": 0}), dict)
        with self.assertRaises(ValueError):
            run_retry({"count": 0, "limit": -1})

    # {"責務":"agent_step_check の limit（下限 1）の境界を確かめる","処理":["limit=1 で dict を返すことを確かめる","limit=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_step_check_limit_boundary(self):
        self.assertIsInstance(run_step({"count": 0, "limit": 1}), dict)
        with self.assertRaises(ValueError):
            run_step({"count": 0, "limit": 0})

    # {"責務":"agent_step_limit_check の limit（下限 1）の境界を確かめる","処理":["limit=1 で dict を返すことを確かめる","limit=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_step_limit_check_limit_boundary(self):
        self.assertIsInstance(run_step_limit({"steps": 0, "limit": 1}), dict)
        with self.assertRaises(ValueError):
            run_step_limit({"steps": 0, "limit": 0})

    # {"責務":"agent_tool_arg_count_check の limit（下限 1）の境界を確かめる","処理":["limit=1 で dict を返すことを確かめる","limit=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_tool_arg_count_check_limit_boundary(self):
        self.assertIsInstance(run_tool_arg_count({"count": 0, "limit": 1}), dict)
        with self.assertRaises(ValueError):
            run_tool_arg_count({"count": 0, "limit": 0})

    # {"責務":"agent_tool_count_check の limit（下限 1）の境界を確かめる","処理":["limit=1 で dict を返すことを確かめる","limit=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_agent_tool_count_check_limit_boundary(self):
        self.assertIsInstance(run_tool_count({"tool_count": 0, "limit": 1}), dict)
        with self.assertRaises(ValueError):
            run_tool_count({"tool_count": 0, "limit": 0})

    # {"責務":"batch_mem_check の batches（下限 1）の境界を確かめる","処理":["batches=1 で dict を返すことを確かめる","batches=0 で ValueError になることを確かめる"],"引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"境界の一つ下で期待どおり発生する"}}
    def test_batch_mem_check_batches_boundary(self):
        self.assertIsInstance(run_batch_mem({"batches": 1, "per_batch_mb": 0, "free_mb": 0}), dict)
        with self.assertRaises(ValueError):
            run_batch_mem({"batches": 0, "per_batch_mb": 0, "free_mb": 0})


if __name__ == "__main__":
    unittest.main()
