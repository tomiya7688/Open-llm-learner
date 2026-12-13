# 並列数の設定を実行スレッド数へ反映する（U931）の試験。コア数・上限・torch の呼び出しはモックで固定する。
# {"責務":{"module":"clamp_parallel・apply_parallel と trainer.apply_parallel_setting の丸めと反映を確かめる"},"引数":[],"戻り値":[],"副作用":"torch.set_num_threads をモックに置き換える（実スレッド数は変えない）"}
import unittest
from unittest import mock

import resources
import trainer


class ParallelApplyTest(unittest.TestCase):
    # {"責務":{"ParallelApplyTest":"並列数の丸めと反映を確かめる"},"引数":[],"戻り値":[]}

    # {"責務":{"test_none_keeps_default":"指定が無い時は None を返し、既定のまま（torch を呼ばない）"},
    #  "処理":["clamp_parallel(None) は None","trainer.apply_parallel_setting は headroom_parallel が無いと None で、torch を呼ばない"]}
    def test_none_keeps_default(self):
        self.assertIsNone(resources.clamp_parallel(None, 8, 4))
        with mock.patch("torch.set_num_threads") as st:
            self.assertIsNone(trainer.apply_parallel_setting({"threads": 0}, {}))
            st.assert_not_called()

    # {"責務":{"test_zero_and_negative_become_one":"0 や負の指定は 1 に丸める"}}
    def test_zero_and_negative_become_one(self):
        self.assertEqual(resources.clamp_parallel(0, 8, 0), 1)
        self.assertEqual(resources.clamp_parallel(-3, 8, 0), 1)

    # {"責務":{"test_over_cores_clamped_to_cores":"論理コア数を超えたらコア数に丸める"}}
    def test_over_cores_clamped_to_cores(self):
        self.assertEqual(resources.clamp_parallel(16, 4, 0), 4)
        self.assertEqual(resources.clamp_parallel(3, 4, 0), 3)

    # {"責務":{"test_never_above_limit":"資源方式の上限より大きくしない（上限を優先する）"}}
    def test_never_above_limit(self):
        self.assertEqual(resources.clamp_parallel(8, 8, 2), 2)
        self.assertEqual(resources.clamp_parallel(8, 8, 0), 8)  # 上限が無い（0）時はコア数まで
        with mock.patch("os.cpu_count", return_value=8), mock.patch("torch.set_num_threads") as st:
            value = trainer.apply_parallel_setting(
                {"headroom_parallel": 6, "threads": 3}, {})
            self.assertEqual(value, 3)
            st.assert_called_once_with(3)

    # {"責務":{"test_result_returns_actual_value":"実際の値が結果に返り、同じ値が torch のスレッド数になる"}}
    def test_result_returns_actual_value(self):
        with mock.patch("os.cpu_count", return_value=4), mock.patch("torch.set_num_threads") as st:
            value = trainer.apply_parallel_setting({"headroom_parallel": 9}, {})
            self.assertEqual(value, 4)
            st.assert_called_once_with(4)
        with mock.patch("torch.set_num_threads") as st:
            self.assertEqual(resources.apply_parallel(3), 3)
            st.assert_called_once_with(3)


if __name__ == "__main__":
    unittest.main()
