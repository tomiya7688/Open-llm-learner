# wire_batch_mem_check の run の振る舞いを確かめる単体試験（unittest）。
# {"責務":{"module":"正常系の dict 返却と、必須項目の欠落・型違い・dict 以外の params の例外を確かめる"},
#  "処理":["正常な値で dict が返ることを確かめる","batches が無い時に ValueError になることを確かめる","per_batch_mb が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待と違う時（unittest が報告する）"}}
import unittest

from wire_batch_mem_check import run


# {"責務":"wire_batch_mem_check の run を確かめる試験の集まり"}
class TestWireBatchMemCheck(unittest.TestCase):
    # {"責務":"正常な値で dict が返ることを確かめる","処理":["batches=4、per_batch_mb=512.0、free_mb=4096.0 で run を呼ぶ","戻り値が dict であることを確かめる"]}
    def test_returns_dict(self):
        # 4 * 512.0 = 2048.0 MB は空き 4096.0 MB に収まる
        result = run({"batches": 4, "per_batch_mb": 512.0, "free_mb": 4096.0})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])

    # {"責務":"batches が無い時に ValueError になることを確かめる","処理":["batches を含まない params で run を呼ぶ","ValueError が出ることを確かめる"]}
    def test_missing_batches_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"per_batch_mb": 512.0, "free_mb": 4096.0})

    # {"責務":"per_batch_mb が文字列の時に ValueError になることを確かめる","処理":["per_batch_mb に文字列を入れて run を呼ぶ","ValueError が出ることを確かめる"]}
    def test_string_per_batch_mb_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"batches": 4, "per_batch_mb": "512", "free_mb": 4096.0})

    # {"責務":"params が list の時に TypeError になることを確かめる","処理":["params に list を渡して run を呼ぶ","TypeError が出ることを確かめる"]}
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([1, 2, 3])


if __name__ == "__main__":
    unittest.main()
