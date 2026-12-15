# 時間帯に合わせた学習の開始・停止の判定（schedule_gate.py・U3721）の試験。
import unittest

import schedule_gate as sg


# {"責務":{"ScheduleGateTest":"時間帯の内外と実行状態の組み合わせ、および不正な入力の拒否を確かめる"}}
class ScheduleGateTest(unittest.TestCase):
    # {"責務":{"test_run_inside_when_stopped":"時間帯に入っていて止まっている時に run になることを確かめる"},
    #  "処理":["夜の時間帯（22〜6 時）の中の 23 時・止まっている状態で run を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_run_inside_when_stopped(self):
        self.assertEqual(sg.action_for(23, 22, 6, False), "run")

    # {"責務":{"test_pause_outside_when_running":"時間帯の外で動いている時に pause になることを確かめる"},
    #  "処理":["夜の時間帯の外の 12 時・動いている状態で pause を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_pause_outside_when_running(self):
        self.assertEqual(sg.action_for(12, 22, 6, True), "pause")

    # {"責務":{"test_keep_when_state_matches":"状態がすでに望ましい時に keep になることを確かめる"},
    #  "処理":["時間帯の中・動作中と、時間帯の外・停止中の両方で keep を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_keep_when_state_matches(self):
        self.assertEqual(sg.action_for(23, 22, 6, True), "keep")
        self.assertEqual(sg.action_for(12, 22, 6, False), "keep")

    # {"責務":{"test_end_hour_is_outside":"終了の時ちょうどは時間帯の外として扱われることを確かめる"},
    #  "処理":["9 時から 17 時で、17 時・動作中は pause、17 時・停止中は keep になるか確かめる"],"引数":{},"戻り値":[]}
    def test_end_hour_is_outside(self):
        self.assertEqual(sg.action_for(17, 9, 17, True), "pause")
        self.assertEqual(sg.action_for(17, 9, 17, False), "keep")

    # {"責務":{"test_start_hour_is_inside":"開始の時ちょうどは時間帯の中として扱われることを確かめる"},
    #  "処理":["22 時・停止中は run になるか確かめる"],"引数":{},"戻り値":[]}
    def test_start_hour_is_inside(self):
        self.assertEqual(sg.action_for(22, 22, 6, False), "run")

    # {"責務":{"test_rejects_bad_running":"running が bool でない時に ValueError になることを確かめる"},
    #  "処理":["0・None・文字列を与えて ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_rejects_bad_running(self):
        for bad in (0, 1, None, "yes"):
            with self.assertRaises(ValueError):
                sg.action_for(23, 22, 6, bad)

    # {"責務":{"test_rejects_bad_hour_and_window":"時・開始・終了が範囲外、または開始と終了が同じ時に拒否されることを確かめる"},
    #  "処理":["24 時・開始と終了が同じ・bool の時を与えて ValueError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_rejects_bad_hour_and_window(self):
        with self.assertRaises(ValueError):
            sg.action_for(24, 22, 6, False)
        with self.assertRaises(ValueError):
            sg.action_for(3, 5, 5, False)
        with self.assertRaises(ValueError):
            sg.action_for(True, 22, 6, False)

    # {"責務":{"test_window_across_midnight_stopped":"22 時から 6 時の跨ぎの時間帯で、止まっている時の判定を確かめる"},
    #  "処理":["21 時は時間帯の外で keep、22 時と 5 時は中で run、6 時は外で keep になるか確かめる"],"引数":{},"戻り値":[]}
    def test_window_across_midnight_stopped(self):
        # 開始の前の 21 時は時間帯の外なので、止まったままにする
        self.assertEqual(sg.action_for(21, 22, 6, False), "keep")
        # 開始の 22 時と、深夜の 5 時は時間帯の中なので、動かす
        self.assertEqual(sg.action_for(22, 22, 6, False), "run")
        self.assertEqual(sg.action_for(5, 22, 6, False), "run")
        # 終了の 6 時ちょうどは時間帯の外なので、止まったままにする
        self.assertEqual(sg.action_for(6, 22, 6, False), "keep")

    # {"責務":{"test_window_across_midnight_running":"22 時から 6 時の跨ぎの時間帯で、動いている時の判定を確かめる"},
    #  "処理":["21 時と 6 時は時間帯の外で pause、22 時と 5 時は中で keep になるか確かめる"],"引数":{},"戻り値":[]}
    def test_window_across_midnight_running(self):
        # 開始の前の 21 時は時間帯の外なので、止める
        self.assertEqual(sg.action_for(21, 22, 6, True), "pause")
        # 開始の 22 時と深夜の 5 時は時間帯の中なので、動かし続ける
        self.assertEqual(sg.action_for(22, 22, 6, True), "keep")
        self.assertEqual(sg.action_for(5, 22, 6, True), "keep")
        # 終了の 6 時ちょうどは時間帯の外なので、止める
        self.assertEqual(sg.action_for(6, 22, 6, True), "pause")


if __name__ == "__main__":
    unittest.main()
