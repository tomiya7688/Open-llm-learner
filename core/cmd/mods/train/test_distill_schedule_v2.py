# distill_schedule_v2 の蒸留割合・カリキュラム順・可変容量・損失混合の試験（Issue #142）。
# {"責務":{"module":"distill_schedule_v2 の各関数の正常系と異常系を unittest で確かめる"}}
import unittest

from distill_schedule_v2 import blend_loss, capacity_schedule, curriculum_order, mix_weight


# {"責務":"mix_weight の境界値と向きを確かめる試験群","処理":["教師優先の始点・中点・終点を確かめる","逆向きの割合を確かめる","範囲外・型違いを拒否することを確かめる"],"補足":"浮動小数点は assertAlmostEqual で比べる"}
class MixWeightTest(unittest.TestCase):
    # 教師優先では step 0 で 1.0、終点で 0.0、中点で 0.5 になる
    def test_teacher_first_endpoints_and_middle(self):
        self.assertEqual(mix_weight(0, 10), 1.0)
        self.assertEqual(mix_weight(10, 10), 0.0)
        self.assertAlmostEqual(mix_weight(5, 10), 0.5)

    # 教師優先でない場合は 0.0 から 1.0 へ増える
    def test_reversed_direction(self):
        self.assertEqual(mix_weight(0, 4, teacher_first=False), 0.0)
        self.assertEqual(mix_weight(4, 4, teacher_first=False), 1.0)
        self.assertAlmostEqual(mix_weight(1, 4, teacher_first=False), 0.25)

    # 戻り値は常に float で、0.0 から 1.0 の範囲に収まる
    def test_returns_float_in_unit_range(self):
        for step in range(0, 8):
            value = mix_weight(step, 7)
            self.assertIsInstance(value, float)
            self.assertTrue(0.0 <= value <= 1.0)

    # total_steps が 1 のときは step 0 と 1 だけが有効になる
    def test_single_step_total(self):
        self.assertEqual(mix_weight(0, 1), 1.0)
        self.assertEqual(mix_weight(1, 1), 0.0)

    # step が負、または total_steps を超えると ValueError になる
    def test_step_out_of_range_rejected(self):
        with self.assertRaisesRegex(ValueError, "step"):
            mix_weight(-1, 10)
        with self.assertRaisesRegex(ValueError, "step"):
            mix_weight(11, 10)

    # bool は int の部分類だが、step と total_steps のどちらでも拒否する
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):
            mix_weight(True, 10)
        with self.assertRaises(ValueError):
            mix_weight(0, True)

    # total_steps が 0 以下、または int でない場合は拒否する
    def test_total_steps_invalid_rejected(self):
        with self.assertRaisesRegex(ValueError, "total_steps"):
            mix_weight(0, 0)
        with self.assertRaises(ValueError):
            mix_weight(0, 2.5)


# {"責務":"curriculum_order の順序と検査を確かめる試験群","処理":["昇順と安定性を確かめる","空・非数・bool・非有限を拒否することを確かめる"]}
class CurriculumOrderTest(unittest.TestCase):
    # 難易度の昇順に添字が並ぶ
    def test_ascending_order(self):
        self.assertEqual(curriculum_order([3, 1, 2]), [1, 2, 0])

    # 同じ難易度の添字は元の順序を保つ（安定ソート）
    def test_stable_for_ties(self):
        self.assertEqual(curriculum_order([2, 1, 2, 1]), [1, 3, 0, 2])

    # 小数や負の数も順序に含める
    def test_float_and_negative(self):
        self.assertEqual(curriculum_order([0.5, -1.0, 0.25]), [1, 2, 0])

    # 空の list は拒否する
    def test_empty_rejected(self):
        with self.assertRaisesRegex(ValueError, "difficulties"):
            curriculum_order([])

    # 数でない要素、bool、非有限な値は拒否する
    def test_non_number_bool_and_nonfinite_rejected(self):
        with self.assertRaisesRegex(ValueError, "数"):
            curriculum_order([1, "2"])
        with self.assertRaises(ValueError):
            curriculum_order([True, 0])
        with self.assertRaisesRegex(ValueError, "有限"):
            curriculum_order([1.0, float("nan")])


# {"責務":"capacity_schedule の線形な広がりと検査を確かめる試験群","処理":["先頭と末尾、整数であることを確かめる","単調増加と丸めを確かめる","不正な引数を拒否することを確かめる"]}
class CapacityScheduleTest(unittest.TestCase):
    # 先頭が min_width、末尾が max_width になる
    def test_endpoints(self):
        widths = capacity_schedule(5, 2, 10)
        self.assertEqual(widths[0], 2)
        self.assertEqual(widths[-1], 10)
        self.assertEqual(len(widths), 5)

    # 要素はすべて int で、単調に増えない列にはならない
    def test_integers_and_nondecreasing(self):
        widths = capacity_schedule(7, 1, 8)
        for width in widths:
            self.assertIsInstance(width, int)
        self.assertEqual(widths, sorted(widths))

    # 割り切れない場合も四捨五入で決定的に求まる（1 → 4 を 4 step で分ける）
    def test_rounding_is_deterministic(self):
        self.assertEqual(capacity_schedule(4, 1, 4), [1, 2, 3, 4])
        self.assertEqual(capacity_schedule(3, 1, 2), [1, 2, 2])

    # min_width と max_width が同じなら全 step が同じ幅になる
    def test_constant_when_equal(self):
        self.assertEqual(capacity_schedule(3, 4, 4), [4, 4, 4])

    # total_steps が 1 のときは min_width を 1 つだけ返す
    def test_single_step(self):
        self.assertEqual(capacity_schedule(1, 3, 9), [3])

    # total_steps が 1 未満、または bool のときは拒否する
    def test_total_steps_invalid_rejected(self):
        with self.assertRaisesRegex(ValueError, "total_steps"):
            capacity_schedule(0, 1, 2)
        with self.assertRaises(ValueError):
            capacity_schedule(True, 1, 2)

    # min_width が 1 未満、または max_width が min_width 未満なら拒否する
    def test_width_invalid_rejected(self):
        with self.assertRaisesRegex(ValueError, "min_width"):
            capacity_schedule(3, 0, 2)
        with self.assertRaisesRegex(ValueError, "max_width"):
            capacity_schedule(3, 5, 4)


# {"責務":"blend_loss の混合と検査を確かめる試験群","処理":["教師優先の割合で混ぜることを確かめる","非有限な損失と不正な step を拒否することを確かめる"]}
class BlendLossTest(unittest.TestCase):
    # step 0 は教師の損失そのもの、終点は生徒の損失そのものになる
    def test_endpoints_follow_teacher_then_student(self):
        self.assertEqual(blend_loss(2.0, 5.0, 0, 10), 2.0)
        self.assertEqual(blend_loss(2.0, 5.0, 10, 10), 5.0)

    # 中点では両者の平均になる
    def test_midpoint_is_average(self):
        self.assertAlmostEqual(blend_loss(2.0, 4.0, 5, 10), 3.0)

    # 損失が非有限、または数でない場合は ValueError になる
    def test_nonfinite_or_non_number_rejected(self):
        with self.assertRaisesRegex(ValueError, "有限"):
            blend_loss(float("inf"), 1.0, 0, 10)
        with self.assertRaisesRegex(ValueError, "数"):
            blend_loss(1.0, "x", 0, 10)
        with self.assertRaises(ValueError):
            blend_loss(True, 1.0, 0, 10)


if __name__ == "__main__":
    unittest.main()
