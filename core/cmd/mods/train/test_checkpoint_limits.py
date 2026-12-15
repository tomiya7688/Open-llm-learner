# チェックポイントの保持数と容量の上限（checkpoint_limits.py・U3713）の試験。
import unittest

import checkpoint_limits as cl


# {"責務":{"CheckpointLimitsTest":"新しい順に残す判断、上限の拒否、入力の形の拒否を確かめる"}}
class CheckpointLimitsTest(unittest.TestCase):
    # {"責務":{"_ckpt":"試験用のチェックポイントの 1 件を作る"},"処理":["name・step・bytes を dict にする"],
    #  "引数":{"name":"名前","step":"手順番号","size":"バイト数"},"戻り値":{"item":"チェックポイントの dict"}}
    def _ckpt(self, name, step, size):
        return {"name": name, "step": step, "bytes": size}

    # {"責務":{"test_count_limit_keeps_newest":"件数の上限で、新しい順に残り古いものが削除されることを確かめる"},
    #  "処理":["3 件に上限 2 を与える","最も古い 1 件だけが削除候補になるか確かめる"],"引数":{},"戻り値":[]}
    def test_count_limit_keeps_newest(self):
        items = [self._ckpt("a", 100, 10), self._ckpt("b", 200, 10), self._ckpt("c", 300, 10)]
        self.assertEqual(cl.plan_keep(items, 2, 1000), ["a"])

    # {"責務":{"test_byte_limit_applies":"容量の上限で古いものから削除候補になることを確かめる"},
    #  "処理":["容量の合計が上限を超えるまで新しい順に残す","残りが削除候補になるか確かめる"],"引数":{},"戻り値":[]}
    def test_byte_limit_applies(self):
        items = [self._ckpt("a", 1, 40), self._ckpt("b", 2, 40), self._ckpt("c", 3, 40)]
        # 新しい c と b で 80 バイト。a を足すと 120 で上限 100 を超える
        self.assertEqual(cl.plan_keep(items, 10, 100), ["a"])

    # {"責務":{"test_input_order_does_not_matter":"一覧の並びに関係なく step の大きい順で判断されることを確かめる"},
    #  "処理":["逆順の一覧で同じ結果になるか確かめる"],"引数":{},"戻り値":[]}
    def test_input_order_does_not_matter(self):
        items = [self._ckpt("c", 300, 10), self._ckpt("a", 100, 10), self._ckpt("b", 200, 10)]
        # c が残り、削除候補は古い順の a, b
        self.assertEqual(cl.plan_keep(items, 1, 1000), ["a", "b"])

    # {"責務":{"test_nothing_deleted_when_within_limits":"上限内なら削除候補が空になることを確かめる"},
    #  "処理":["上限ちょうどの件数と容量を与える"],"引数":{},"戻り値":[]}
    def test_nothing_deleted_when_within_limits(self):
        items = [self._ckpt("a", 1, 50), self._ckpt("b", 2, 50)]
        self.assertEqual(cl.plan_keep(items, 2, 100), [])

    # {"責務":{"test_empty_list":"空の一覧では削除候補が空になることを確かめる"},"処理":["空の一覧を与える"],"引数":{},"戻り値":[]}
    def test_empty_list(self):
        self.assertEqual(cl.plan_keep([], 0, 0), [])

    # {"責務":{"test_zero_limits_delete_all":"上限が 0 の時は全て削除候補になることを確かめる"},
    #  "処理":["件数の上限を 0 にする"],"引数":{},"戻り値":[]}
    def test_zero_limits_delete_all(self):
        items = [self._ckpt("a", 1, 5), self._ckpt("b", 2, 5)]
        self.assertEqual(cl.plan_keep(items, 0, 100), ["a", "b"])

    # {"責務":{"test_input_not_mutated":"引数の一覧が変更されないことを確かめる"},"処理":["前後で一覧を比べる"],"引数":{},"戻り値":[]}
    def test_input_not_mutated(self):
        items = [self._ckpt("b", 2, 5), self._ckpt("a", 1, 5)]
        before = [dict(item) for item in items]
        cl.plan_keep(items, 1, 100)
        self.assertEqual(items, before)

    # {"責務":{"test_negative_limits_rejected":"負の上限が拒否されることを確かめる"},
    #  "処理":["件数と容量の負の値を与え、ValueError になるか確かめる"],"引数":{},"戻り値":[]}
    def test_negative_limits_rejected(self):
        with self.assertRaises(ValueError):
            cl.plan_keep([], -1, 0)
        with self.assertRaises(ValueError):
            cl.plan_keep([], 0, -1)

    # {"責務":{"test_non_int_limits_rejected":"int でない上限と bool が拒否されることを確かめる"},
    #  "処理":["float・str・bool の上限を与え、ValueError になるか確かめる"],"引数":{},"戻り値":[]}
    def test_non_int_limits_rejected(self):
        for bad in (1.5, "2", True, None):
            with self.assertRaises(ValueError):
                cl.plan_keep([], bad, 10)
            with self.assertRaises(ValueError):
                cl.plan_keep([], 2, bad)

    # {"責務":{"test_bad_checkpoint_rejected":"形の正しくないチェックポイントと名前の重複が拒否されることを確かめる"},
    #  "処理":["名前なし・step が float・bytes が負・名前の重複を与える"],"引数":{},"戻り値":[]}
    def test_bad_checkpoint_rejected(self):
        with self.assertRaises(ValueError):
            cl.plan_keep([{"step": 1, "bytes": 1}], 1, 10)
        with self.assertRaises(ValueError):
            cl.plan_keep([self._ckpt("a", 1.0, 1)], 1, 10)
        with self.assertRaises(ValueError):
            cl.plan_keep([self._ckpt("a", 1, -1)], 1, 10)
        with self.assertRaises(ValueError):
            cl.plan_keep([self._ckpt("a", 1, 1), self._ckpt("a", 2, 1)], 2, 10)
        with self.assertRaises(ValueError):
            cl.plan_keep("not a list", 1, 10)


if __name__ == "__main__":
    unittest.main()
