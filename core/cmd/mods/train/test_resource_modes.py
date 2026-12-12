# 応答待ちの優先度・占有の方式・GPU 使用中の退避（resource_modes.py・U396）の試験。検知と OS の呼び出しはモックで固定する。
# {"責務":{"module":"validate_modes・detect_gpu_busy・ResourceModes の切り替えと pause_file の操作"}}
import os
import tempfile
import unittest
from unittest import mock

import resource_modes as rm
import resources


def make(cfg=None, detect=None):
    # {"責務":{"make":"nice の読み取りを固定した ResourceModes を作る試験用の補助"},"引数":{"cfg":"設定","detect":"検知関数"},"戻り値":{"obj":"ResourceModes"}}
    with mock.patch("os.getpriority", return_value=2):
        return rm.ResourceModes(cfg or {}, detect=detect)


class ValidateTest(unittest.TestCase):
    # {"責務":{"test_defaults":"空の設定は既定（limited・退避なし）で補う"}}
    def test_defaults(self):
        m = rm.validate_modes({})
        self.assertEqual(m["serve_mode"], "limited")
        self.assertFalse(m["yield_when_gpu_busy"])

    # {"責務":{"test_bad_serve_mode_rejected":"不正な serve_mode を拒否する"}}
    def test_bad_serve_mode_rejected(self):
        for bad in ("fast", "", None, 1):
            with self.assertRaises(rm.ResourceModeError):
                rm.validate_modes({"serve_mode": bad})

    # {"責務":{"test_bad_values_rejected":"範囲外・型違いの値を拒否する"}}
    def test_bad_values_rejected(self):
        for cfg in ({"idle_nice": 20}, {"busy_nice": -1}, {"idle_threads": 0}, {"busy_threads": True},
                    {"gpu_busy_min_mb": 0}, {"yield_when_gpu_busy": "yes"}, {"idle_nice": 1.5}):
            with self.assertRaises(rm.ResourceModeError, msg=str(cfg)):
                rm.validate_modes(cfg)


class SwitchTest(unittest.TestCase):
    # {"責務":{"test_limited_switches_nice_and_threads":"limited は待機で nice を上げ threads を下げ、応答で戻す"}}
    def test_limited_switches_nice_and_threads(self):
        c = make({"idle_nice": 10, "busy_nice": 0, "idle_threads": 1, "busy_threads": 4})
        with mock.patch("os.setpriority") as sp, mock.patch("torch.set_num_threads") as st:
            self.assertEqual(c.on_idle()["nice_applied"], 12)  # 開始時 2 + 10
            self.assertEqual(c.on_busy()["nice_applied"], 2)  # 開始時の値へ戻す
        self.assertEqual([x.args[2] for x in sp.call_args_list], [12, 2])
        self.assertEqual([x.args[0] for x in st.call_args_list], [1, 4])

    # {"責務":{"test_nice_capped_at_19":"優先度は 19 を超えない"}}
    def test_nice_capped_at_19(self):
        c = make({"idle_nice": 19})
        with mock.patch("os.setpriority") as sp:
            c.on_idle()
        self.assertEqual(sp.call_args.args[2], 19)

    # {"責務":{"test_restore_failure_is_warning":"戻す方向の権限不足は例外にせず警告に残す"}}
    def test_restore_failure_is_warning(self):
        c = make({})
        with mock.patch("os.setpriority", side_effect=PermissionError("denied")), mock.patch("torch.set_num_threads"):
            r = c.on_busy()
        self.assertIsNone(r["nice_applied"])
        self.assertIn("nice", c.warnings[0])

    # {"責務":{"test_full_changes_nothing":"full は常に使い切るので切り替えない"}}
    def test_full_changes_nothing(self):
        c = make({"serve_mode": "full"})
        with mock.patch("os.setpriority") as sp, mock.patch("torch.set_num_threads") as st:
            c.on_idle()
            c.on_busy()
        sp.assert_not_called()
        st.assert_not_called()

    # {"責務":{"test_busy_threads_auto":"busy_threads が 0 なら CPU のコア数にする"}}
    def test_busy_threads_auto(self):
        c = make({})
        with mock.patch("os.setpriority"), mock.patch("torch.set_num_threads") as st, mock.patch("os.cpu_count", return_value=6):
            c.on_busy()
        st.assert_called_once_with(6)


class YieldTest(unittest.TestCase):
    # {"責務":{"test_disabled_by_default":"既定では検知もせず退避しない"}}
    def test_disabled_by_default(self):
        det = mock.Mock(return_value=True)
        c = make({"pause_file": "x"}, detect=det)
        self.assertEqual(c.poll_gpu(), "disabled")
        det.assert_not_called()

    # {"責務":{"test_undetectable_stays_disabled_with_warning":"検知できない時は無効のまま警告する"}}
    def test_undetectable_stays_disabled_with_warning(self):
        c = make({"yield_when_gpu_busy": True, "pause_file": "x"}, detect=lambda mb: None)
        self.assertFalse(c.yield_enabled)
        self.assertEqual(c.poll_gpu(), "disabled")
        self.assertIn("検知できない", c.warnings[0])

    # {"責務":{"test_requires_pause_file":"pause_file が空なら無効のまま警告する"}}
    def test_requires_pause_file(self):
        c = make({"yield_when_gpu_busy": True}, detect=lambda mb: False)
        self.assertFalse(c.yield_enabled)
        self.assertIn("pause_file", c.warnings[0])

    # {"責務":{"test_busy_creates_and_idle_removes_pause_file":"使用中は印を立て、使われなくなったら自分の印だけを外す"}}
    def test_busy_creates_and_idle_removes_pause_file(self):
        state = {"busy": True}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "pause")
            c = make({"yield_when_gpu_busy": True, "pause_file": p}, detect=lambda mb: state["busy"])
            self.assertEqual(c.poll_gpu(), "created")
            self.assertTrue(resources.pause_requested(p))
            self.assertEqual(c.poll_gpu(), "unchanged")
            state["busy"] = False
            self.assertEqual(c.poll_gpu(), "removed")
            self.assertFalse(resources.pause_requested(p))

    # {"責務":{"test_foreign_pause_file_kept":"他（時間帯の判定など）が立てた印は外さない"}}
    def test_foreign_pause_file_kept(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "pause")
            open(p, "w").close()
            c = make({"yield_when_gpu_busy": True, "pause_file": p}, detect=lambda mb: False)
            self.assertEqual(c.poll_gpu(), "unchanged")
            self.assertTrue(resources.pause_requested(p))

    # {"責務":{"test_detection_lost_keeps_mark":"途中で検知できなくなっても印は変えない"}}
    def test_detection_lost_keeps_mark(self):
        seq = iter([True, True, None])  # 生成時・1 回目・2 回目
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "pause")
            c = make({"yield_when_gpu_busy": True, "pause_file": p}, detect=lambda mb: next(seq))
            self.assertEqual(c.poll_gpu(), "created")  # 生成時の確認で 1 回目を消費済み
            self.assertEqual(c.poll_gpu(), "undetected")
            self.assertTrue(resources.pause_requested(p))


class UpdateTest(unittest.TestCase):
    # {"責務":{"test_update_applies_to_idle_state":"待機中に idle_threads・idle_nice を変えると、すぐ反映される（U712）"}}
    def test_update_applies_to_idle_state(self):
        c = make({})
        with mock.patch("os.setpriority") as sp, mock.patch.object(c, "_set_threads", return_value=3) as st:
            r = c.update({"idle_threads": 3, "idle_nice": 7})
        self.assertEqual(r["modes"]["idle_threads"], 3)
        sp.assert_called_with(os.PRIO_PROCESS, 0, 9)  # 開始時の nice 2 + 7
        st.assert_called_with(3)
        self.assertEqual(r["applied"]["threads_applied"], 3)

    # {"責務":{"test_update_applies_busy_state_when_busy":"応答中に変えると busy 側の値が反映される"}}
    def test_update_applies_busy_state_when_busy(self):
        c = make({})
        with mock.patch("os.setpriority"), mock.patch.object(c, "_set_threads", return_value=4) as st:
            c.on_busy()
            c.update({"busy_threads": 4, "idle_threads": 2})
        st.assert_called_with(4)
        with mock.patch("os.setpriority"), mock.patch.object(c, "_set_threads", return_value=2) as st:
            c.on_idle()
        st.assert_called_with(2)

    # {"責務":{"test_update_rejects_and_keeps_old":"誤りや未知の項目は拒否し、今の設定を変えない"}}
    def test_update_rejects_and_keeps_old(self):
        c = make({})
        for bad in ({"idle_threads": 0}, {"serve_mode": "x"}, {"nope": 1}, {"idle_nice": True}, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(rm.ResourceModeError):
                    c.update(bad)
        self.assertEqual(c.modes["idle_threads"], rm.DEFAULTS["idle_threads"])

    # {"責務":{"test_update_full_changes_nothing":"full の時は変更を保存するが、優先度とスレッドは触らない"}}
    def test_update_full_changes_nothing(self):
        c = make({"serve_mode": "full"})
        with mock.patch("os.setpriority") as sp:
            r = c.update({"idle_threads": 5})
        sp.assert_not_called()
        self.assertEqual(r["applied"], {"nice_applied": None, "threads_applied": 0})
        self.assertEqual(c.modes["idle_threads"], 5)

    # {"責務":{"test_update_turning_off_yield_removes_own_mark":"退避を切ると、自分が立てた印は外れ、他の印は残る"}}
    def test_update_turning_off_yield_removes_own_mark(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "pause")
            c = make({"yield_when_gpu_busy": True, "pause_file": p}, detect=lambda mb: True)
            c.poll_gpu()
            self.assertTrue(resources.pause_requested(p))
            with mock.patch("os.setpriority"), mock.patch.object(c, "_set_threads", return_value=1):
                c.update({"yield_when_gpu_busy": False})
            self.assertFalse(resources.pause_requested(p))
            self.assertFalse(c.yield_enabled)

    # {"責務":{"test_update_enabling_yield_without_detection_warns":"退避を入れても検知できなければ無効のままで、警告を返す"}}
    def test_update_enabling_yield_without_detection_warns(self):
        c = make({"pause_file": "/tmp/x-pause"}, detect=lambda mb: None)
        with mock.patch("os.setpriority"), mock.patch.object(c, "_set_threads", return_value=1):
            r = c.update({"yield_when_gpu_busy": True})
        self.assertFalse(c.yield_enabled)
        self.assertTrue(any("検知できない" in w for w in r["warnings"]))


class DetectTest(unittest.TestCase):
    # {"責務":{"test_no_smi_returns_none":"nvidia-smi が無ければ None"}}
    def test_no_smi_returns_none(self):
        with mock.patch("shutil.which", return_value=None):
            self.assertIsNone(rm.detect_gpu_busy(256))

    # {"責務":{"test_other_process_counts_own_does_not":"自分の pid は除き、他のプロセスが閾値以上なら使用中"}}
    def test_other_process_counts_own_does_not(self):
        def run(out):
            return mock.Mock(stdout=out)
        with mock.patch("shutil.which", return_value="/x/nvidia-smi"):
            with mock.patch("subprocess.run", return_value=run("100, 5000\n")):
                self.assertFalse(rm.detect_gpu_busy(256, own_pid=100))
                self.assertTrue(rm.detect_gpu_busy(256, own_pid=1))
            with mock.patch("subprocess.run", return_value=run("200, 10\n")):
                self.assertFalse(rm.detect_gpu_busy(256, own_pid=1))  # 閾値未満
            with mock.patch("subprocess.run", return_value=run("")):
                self.assertFalse(rm.detect_gpu_busy(256, own_pid=1))
            with mock.patch("subprocess.run", return_value=run("garbage")):
                self.assertIsNone(rm.detect_gpu_busy(256, own_pid=1))


if __name__ == "__main__":
    unittest.main()
