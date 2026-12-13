# 走行中の資源の上限の反映（resource_modes.py の reload・発行と、trainer.py の reread_live_modes・U831）の試験。OS の呼び出しはモックで固定する。
# {"責務":{"module":"publish_live・live_version・ResourceModes.reload の検査と適用、trainer.reread_live_modes の区間ごとの読み直し"}}
import unittest
from unittest import mock

import resource_modes as rm
import trainer


def make(cfg=None):
    # {"責務":{"make":"nice の読み取りを固定した ResourceModes を作る試験用の補助"},"引数":{"cfg":"設定"},"戻り値":{"obj":"ResourceModes"}}
    with mock.patch("os.getpriority", return_value=2):
        return rm.ResourceModes(cfg or {})


class ReloadTest(unittest.TestCase):
    # {"責務":{"test_unchanged_does_nothing":"変更が無い時は何もせず、OS の呼び出しも無い（結果が変わらない）"}}
    def test_unchanged_does_nothing(self):
        c = make({"idle_nice": 10, "idle_threads": 1})
        before = dict(c.modes)
        with mock.patch("os.setpriority") as sp, mock.patch.object(c, "_set_threads") as st:
            self.assertEqual(c.reload({"idle_nice": 10, "idle_threads": 1, "gpu_busy_min_mb": 256}), [])
        sp.assert_not_called()
        st.assert_not_called()
        self.assertEqual(c.modes, before)

    # {"責務":{"test_changed_idle_limits_applied_when_idle":"待機中に idle_nice・idle_threads が変わると、その場で合わせる"}}
    def test_changed_idle_limits_applied_when_idle(self):
        c = make({"idle_nice": 10, "idle_threads": 1})
        with mock.patch("os.setpriority") as sp, mock.patch.object(c, "_set_threads", return_value=3) as st:
            changed = c.reload({"idle_nice": 7, "idle_threads": 3})
        self.assertEqual(changed, ["idle_nice", "idle_threads"])
        sp.assert_called_once_with(rm.os.PRIO_PROCESS, 0, 9)  # 開始時の nice 2 + 7
        st.assert_called_once_with(3)

    # {"責務":{"test_busy_defers_idle_values":"応答中は busy 側の値を使うので、待機側の変更で優先度を動かさない"}}
    def test_busy_defers_idle_values(self):
        c = make({})
        with mock.patch("os.setpriority"), mock.patch.object(c, "_set_threads", return_value=1):
            c.on_busy()
        with mock.patch("os.setpriority") as sp, mock.patch.object(c, "_set_threads") as st:
            c.reload({"idle_nice": 5})
        sp.assert_not_called()
        st.assert_not_called()
        self.assertEqual(c.modes["idle_nice"], 5)

    # {"責務":{"test_invalid_rejected_and_keeps_old":"不正な値は ResourceModeError で拒否し、今の上限を変えない"}}
    def test_invalid_rejected_and_keeps_old(self):
        c = make({"idle_nice": 10})
        for bad in ({"idle_nice": 20}, {"gpu_busy_min_mb": 0}, {"idle_threads": True}, {"idle_threads": 0}, [1], None):
            with self.subTest(bad=bad):
                with mock.patch("os.setpriority") as sp:
                    with self.assertRaises(rm.ResourceModeError):
                        c.reload(bad)
                sp.assert_not_called()
        self.assertEqual(c.modes["idle_nice"], 10)

    # {"責務":{"test_gpu_threshold_changes_detection":"gpu_busy_min_mb の変更は、次の GPU 検知の閾値に使われる"}}
    def test_gpu_threshold_changes_detection(self):
        seen = []

        def det(mb):
            seen.append(mb)
            return False
        c = rm.ResourceModes({"yield_when_gpu_busy": True, "pause_file": "/nonexistent/pause", "gpu_busy_min_mb": 256},
                             detect=det)
        self.assertEqual(c.reload({"gpu_busy_min_mb": 1024}), ["gpu_busy_min_mb"])
        c.poll_gpu()
        self.assertEqual(seen[-1], 1024)


class PublishTest(unittest.TestCase):
    # {"責務":{"test_update_publishes_live_settings":"update が成功すると版が進み、発行された上限が読める"}}
    def test_update_publishes_live_settings(self):
        c = make({})
        v = rm.live_version()
        with mock.patch("os.setpriority"), mock.patch.object(c, "_set_threads", return_value=2):
            c.update({"idle_threads": 2})
        self.assertEqual(rm.live_version(), v + 1)
        s = rm.live_settings()
        self.assertEqual(s["idle_threads"], 2)
        self.assertEqual(set(s), set(rm.LIVE_KEYS))

    # {"責務":{"test_rejected_update_publishes_nothing":"拒否された update は発行しない"}}
    def test_rejected_update_publishes_nothing(self):
        c = make({})
        v = rm.live_version()
        with self.assertRaises(rm.ResourceModeError):
            c.update({"idle_threads": 0})
        self.assertEqual(rm.live_version(), v)


class BoundaryTest(unittest.TestCase):
    # {"責務":{"test_change_applies_from_next_section":"学習の途中で変えた上限は、次の checkpoint の区間から適用され、それまでは変わらない"}}
    def test_change_applies_from_next_section(self):
        # 学習が持つ ResourceModes（区間 1）と、配信が持つ ResourceModes（変更の元）を分ける
        train_modes = make({"idle_nice": 10})
        serve_modes = make({"idle_nice": 10})
        seen = rm.live_version()
        with mock.patch("os.setpriority") as sp, mock.patch.object(train_modes, "_set_threads", return_value=1):
            # 区間 1: 変更はまだ無い。読み直しは何もしない
            seen = trainer.reread_live_modes(train_modes, seen)
            self.assertEqual(train_modes.modes["idle_nice"], 10)
            sp.assert_not_called()
            # 区間の途中で配信側が変える（この時点の学習は変わらない）
            with mock.patch("os.setpriority"), mock.patch.object(serve_modes, "_set_threads", return_value=1):
                serve_modes.update({"idle_nice": 4})
            self.assertEqual(train_modes.modes["idle_nice"], 10)
            sp.assert_not_called()
            # 次の checkpoint の境目で読み直し、次の区間から 2 + 4 を適用する
            seen = trainer.reread_live_modes(train_modes, seen)
        self.assertEqual(train_modes.modes["idle_nice"], 4)
        sp.assert_called_once_with(rm.os.PRIO_PROCESS, 0, 6)

    # {"責務":{"test_no_change_keeps_result":"変更が無い区間の読み直しは結果を変えず、OS の呼び出しも無い"}}
    def test_no_change_keeps_result(self):
        train_modes = make({"idle_nice": 10, "idle_threads": 1})
        seen = rm.live_version()
        with mock.patch("os.setpriority") as sp, mock.patch.object(train_modes, "_set_threads") as st:
            for _ in range(3):
                seen = trainer.reread_live_modes(train_modes, seen)
        sp.assert_not_called()
        st.assert_not_called()
        self.assertEqual(train_modes.modes["idle_nice"], 10)

    # {"責務":{"test_bad_publish_warns_and_keeps_running":"発行された値が誤りなら警告を出し、今の上限で続ける"}}
    def test_bad_publish_warns_and_keeps_running(self):
        train_modes = make({"idle_nice": 10})
        seen = rm.live_version()
        rm.publish_live(dict(train_modes.modes, idle_nice=99))  # update を通らない誤った値（発行欄の不正）
        with mock.patch.object(trainer, "emit") as em, mock.patch("os.setpriority") as sp:
            new = trainer.reread_live_modes(train_modes, seen)
        self.assertEqual(new, rm.live_version())
        self.assertEqual(train_modes.modes["idle_nice"], 10)
        sp.assert_not_called()
        self.assertEqual(em.call_args.args[0], "warning")


if __name__ == "__main__":
    unittest.main()
