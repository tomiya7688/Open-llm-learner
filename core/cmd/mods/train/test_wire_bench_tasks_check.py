# wire_bench_tasks_check の run が、params の形を検査し、neo_bench_tasks_check の結果を返すことを確かめる試験。
# {"責務":{"module":"wire_bench_tasks_check.run の正常系と異常系（tasks 無し、文字列、list 以外の params）を確かめる"},
#  "処理":["tasks=[\"qa\", \"summary\"] で dict が返ることを確かめる","tasks が無い時 ValueError になることを確かめる","tasks が文字列の時 ValueError になることを確かめる","params が list の時 TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"テスト結果を標準出力に出す"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待と異なる結果の時（unittest が報告する）"}}
import unittest

from wire_bench_tasks_check import OP_NAME, run


class TestWireBenchTasksCheck(unittest.TestCase):
    # 正常な tasks を渡した時に dict が返ることを確かめる
    def test_returns_dict_for_valid_tasks(self):
        result = run({"tasks": ["qa", "summary"]})
        self.assertIsInstance(result, dict)

    # 操作の名前が固定の文字列であることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_bench_tasks_check_op")

    # tasks が無い時は ValueError になることを確かめる
    def test_missing_tasks_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # tasks が文字列の時は ValueError になることを確かめる
    def test_string_tasks_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"tasks": "qa"})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([])


if __name__ == "__main__":
    unittest.main()
