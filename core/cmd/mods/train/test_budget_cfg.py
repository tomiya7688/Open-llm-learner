# resources.budget_cfg（W03）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"要求の cpu_percent と priority からスレッド数と nice 値を決める budget_cfg の振る舞いを確かめる"}}
import unittest
from unittest import mock

import resources


class BudgetCfgTest(unittest.TestCase):
    # {"責務":{"test_budget_cfg_defaults_and_values":"指定なしは cfg のまま（nice 0・threads 0）、低は nice 10、範囲外は ValueError。権限のない高は nice 0 にして警告を返す。実際の nice は変えない"},
    #  "処理":["指定なしで cfg と同じ値が返り、警告が無いことを確かめる","priority \"低\" で nice 10 になることを確かめる","cpu_percent 200 と priority \"超高\" で ValueError になることを確かめる","権限なしの \"高\" は nice 0 と警告になることを確かめる","os.nice が呼ばれていないことを確かめる"],
    #  "副作用":"なし（os.nice は模擬に置き換え、呼ばれないことを確かめる）",
    #  "エラー":"各確認の失敗は unittest が報告する"}
    def test_budget_cfg_defaults_and_values(self):
        base = {"threads": 0, "nice": 0}
        with mock.patch("os.nice") as nice:
            # 指定なし: 既定のまま（スレッド数の変更なし、nice 0）
            cfg, warnings = resources.budget_cfg(base, {}, 8)
            self.assertEqual(cfg, base)
            self.assertEqual(warnings, [])
            # 低: nice 10 になり、スレッド数は変えない
            cfg, warnings = resources.budget_cfg(base, {"priority": "低"}, 8, privileged=False)
            self.assertEqual((cfg["nice"], cfg["threads"], warnings), (10, 0, []))
            # 範囲外: 占有率 200 と未知の優先度は ValueError
            with self.assertRaises(ValueError):
                resources.budget_cfg(base, {"cpu_percent": 200}, 8)
            with self.assertRaises(ValueError):
                resources.budget_cfg(base, {"priority": "超高"}, 8)
            # 権限のない高（負の nice）は頼まず、nice 0 に戻して警告を一件残す
            cfg, warnings = resources.budget_cfg(base, {"priority": "高"}, 8, privileged=False)
            self.assertEqual(cfg["nice"], 0)
            self.assertEqual(len(warnings), 1)
            # 以上の確認の中で、os.nice は一度も呼ばれていない
            nice.assert_not_called()
        # 入力の cfg は書き換えられていない
        self.assertEqual(base, {"threads": 0, "nice": 0})


if __name__ == "__main__":
    unittest.main()
