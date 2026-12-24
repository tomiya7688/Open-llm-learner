# {"責務":"学習画面の「Neo の学習操作」フォームから呼ばれる neo_call の入口を確かめる（N304）","処理":["許可された名前と配列の引数で成功を確かめる","未知の状態では bad_args を返すことを確かめる"],"引数":"なし","戻り値":"なし（unittest）","副作用":"なし","エラー":"失敗時は unittest が報告する","補足":"画面は名前と JSON の引数を送るため、引数は配列である必要がある"}
import unittest

import neo_call_op as n


class NeoCallEntryTest(unittest.TestCase):
    # {"責務":"許可された名前と配列の引数で成功することを確かめる","処理":["neo_run_status_text に status を渡す","value が実行中の表示になることを確かめる"],"引数":"self","戻り値":"なし","副作用":"なし","エラー":"なし","補足":"-"}
    def test_valid_status_returns_label(self):
        r = n.neo_call({"name": "neo_run_status_text", "args": ["running"]})
        self.assertTrue(r["ok"])
        self.assertEqual(r["value"], "実行中")

    # {"責務":"未知の状態を bad_args で拒否することを確かめる","処理":["未知の status を渡す","ok が偽で bad_args になることを確かめる"],"引数":"self","戻り値":"なし","副作用":"なし","エラー":"なし","補足":"-"}
    def test_unknown_status_is_rejected(self):
        r = n.neo_call({"name": "neo_run_status_text", "args": ["unknown_state"]})
        self.assertFalse(r["ok"])
        self.assertEqual(r["error"], "bad_args")


if __name__ == "__main__":
    unittest.main()
