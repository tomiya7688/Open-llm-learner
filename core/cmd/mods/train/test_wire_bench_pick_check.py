# wire_bench_pick_check.run の入出力の規格（dict 返却・count の検査・TypeError/ValueError）を確かめる単体試験。
# {"責務":{"module":"wire_bench_pick_check.run の正常系と異常系を unittest で確かめる"},
#  "処理":["count=5 で dict が返ることを確かめる","count 無しは ValueError","count が文字列は ValueError","params が list は TypeError"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果で合否を示す"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待と違う結果の時（unittest が報告する）"}}
import unittest

from wire_bench_pick_check import run


# wire_bench_pick_check.run の振る舞いを確かめるテストケースの集まり
class TestWireBenchPickCheck(unittest.TestCase):
    # {"責務":"count=5 の正常系で dict が返ることを確かめる","処理":["run に count=5 を渡す","戻り値が dict であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"戻り値が dict でない時"}}
    def test_count_5_returns_dict(self):
        # 正常系: count=5 で結果が dict として返る
        result = run({"count": 5})
        self.assertIsInstance(result, dict)

    # {"責務":"count が無い時に ValueError になることを確かめる","処理":["count の無い params を渡す","ValueError を期待する"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_missing_count_raises_value_error(self):
        # count が無い場合は ValueError
        with self.assertRaises(ValueError):
            run({})

    # {"責務":"count が文字列の時に ValueError になることを確かめる","処理":["count を文字列にした params を渡す","ValueError を期待する"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"ValueError が出ない時"}}
    def test_string_count_raises_value_error(self):
        # count が文字列は int ではないので ValueError
        with self.assertRaises(ValueError):
            run({"count": "5"})

    # {"責務":"params が list の時に TypeError になることを確かめる","処理":["list の params を渡す","TypeError を期待する"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"TypeError が出ない時"}}
    def test_list_params_raises_type_error(self):
        # params は dict 必須なので list は TypeError
        with self.assertRaises(TypeError):
            run([5])


if __name__ == "__main__":
    unittest.main()
