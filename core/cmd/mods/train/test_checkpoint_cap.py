# チェックポイントの件数・容量の上限（checkpoint_cap.py）の試験。
import unittest

import checkpoint_cap as cc


# {"責務":{"CheckpointCapTest":"上限の無効・件数超過・容量超過・両方・同時刻の順序を確かめる"}}
class CheckpointCapTest(unittest.TestCase):
    # {"責務":{"_entry":"試験用の一覧の 1 件を作る"},"処理":["name・mtime・bytes を dict にする"],
    #  "引数":{"name":"名前","mtime":"更新時刻","size":"バイト数"},"戻り値":{"item":"一覧の 1 件の dict"}}
    def _entry(self, name, mtime, size):
        return {"name": name, "mtime": mtime, "bytes": size}

    # {"責務":{"test_disabled_when_limits_not_positive":"上限が 0 以下の時は無効で、何も消さないことを確かめる"},
    #  "処理":["件数と容量の両方を 0 にする","負の値でも消さないことを確かめる"],"引数":{},"戻り値":[]}
    def test_disabled_when_limits_not_positive(self):
        items = [self._entry("a", 1, 10), self._entry("b", 2, 10)]
        self.assertEqual(cc.plan_cap(items, 0, 0), [])
        self.assertEqual(cc.plan_cap(items, -1, -5), [])

    # {"責務":{"test_count_limit_deletes_oldest":"件数の超過で、古いものから消え新しいものが残ることを確かめる"},
    #  "処理":["3 件に件数上限 2 を与える","最も古い 1 件だけが削除候補になるか確かめる"],"引数":{},"戻り値":[]}
    def test_count_limit_deletes_oldest(self):
        items = [self._entry("a", 100, 10), self._entry("b", 200, 10), self._entry("c", 300, 10)]
        self.assertEqual(cc.plan_cap(items, 2, 0), ["a"])

    # {"責務":{"test_bytes_limit_deletes_oldest":"容量の超過で、古いものから消えることを確かめる"},
    #  "処理":["合計容量が上限を超える例を作る","新しい順に収まる分だけ残ることを確かめる"],"引数":{},"戻り値":[]}
    def test_bytes_limit_deletes_oldest(self):
        items = [self._entry("a", 1, 40), self._entry("b", 2, 40), self._entry("c", 3, 40)]
        # 新しい c と b で 80 バイト。a を足すと 120 で上限 100 を超える
        self.assertEqual(cc.plan_cap(items, 0, 100), ["a"])

    # {"責務":{"test_both_limits_apply":"件数と容量の両方を満たすまで古いものを消すことを確かめる"},
    #  "処理":["件数は足りるが容量が超える例を作る","容量の判断で消す対象が決まることを確かめる","件数と容量の両方が効く例を確かめる"],
    #  "引数":{},"戻り値":[]}
    def test_both_limits_apply(self):
        items = [self._entry("a", 1, 10), self._entry("b", 2, 50), self._entry("c", 3, 50), self._entry("d", 4, 10)]
        # 件数 3 なら a だけ消えるが、容量 100 では d と c の 60 から b を足すと 110 で超えるため b も消える
        self.assertEqual(cc.plan_cap(items, 3, 100), ["a", "b"])
        # 件数 2 の制限では、容量が十分でも古い 2 件を消す
        self.assertEqual(cc.plan_cap(items, 2, 1000), ["a", "b"])

    # {"責務":{"test_same_mtime_uses_name_order":"同じ更新時刻では名前の順で古さを決めることを確かめる"},
    #  "処理":["同時刻の 3 件を用意する","名前の小さいものから消えることを確かめる"],"引数":{},"戻り値":[]}
    def test_same_mtime_uses_name_order(self):
        items = [self._entry("c", 5, 10), self._entry("a", 5, 10), self._entry("b", 5, 10)]
        self.assertEqual(cc.plan_cap(items, 1, 0), ["a", "b"])

    # {"責務":{"test_input_not_mutated_and_empty_ok":"入力を変えず、空の一覧で空を返すことを確かめる"},
    #  "処理":["一覧の順番が変わらないか確かめる","空の一覧が空の結果になるか確かめる"],"引数":{},"戻り値":[]}
    def test_input_not_mutated_and_empty_ok(self):
        items = [self._entry("b", 2, 10), self._entry("a", 1, 10)]
        cc.plan_cap(items, 1, 0)
        self.assertEqual([it["name"] for it in items], ["b", "a"])
        self.assertEqual(cc.plan_cap([], 1, 1), [])


if __name__ == "__main__":
    unittest.main()
