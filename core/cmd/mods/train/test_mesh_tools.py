# mesh_tools（U2402 網目の寸法の換算）の試験。正常系・境界・不正入力を確かめる。
# {"責務":{"MeshToolsTest":"網目の寸法の換算の関数を unittest で確かめる"},
#  "処理":["ピッチの正常系と不正入力を確かめる","内寸の正常系・内寸が 0 以下になる境界・不正入力を確かめる","必要な目数の切り上げと不正入力を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math
import unittest

import mesh_tools


# {"責務":{"MeshToolsTest":"pitch_mm・opening_mm・mesh_for_opening の挙動を試験する"},
#  "処理":["各関数の正常系を期待値と比べる","境界値（線の太さ 0、内寸ちょうど 0）を確かめる","0 以下・負・bool・文字列・有限でない値で ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{},"エラー":{}}
class MeshToolsTest(unittest.TestCase):

    # 目数 10（1 インチ 10 目）のピッチは 2.54 mm
    def test_pitch_mm_normal(self):
        self.assertAlmostEqual(mesh_tools.pitch_mm(10), 2.54, places=9)

    # 目数が大きいほどピッチは小さくなる
    def test_pitch_mm_smaller_for_more_mesh(self):
        self.assertLess(mesh_tools.pitch_mm(20), mesh_tools.pitch_mm(10))

    # 目数 1 のピッチは 25.4 mm そのもの
    def test_pitch_mm_boundary_one(self):
        self.assertAlmostEqual(mesh_tools.pitch_mm(1), 25.4, places=9)

    # 小数の目数も受け付ける
    def test_pitch_mm_fractional_mesh(self):
        self.assertAlmostEqual(mesh_tools.pitch_mm(2.5), 10.16, places=9)

    # 文字列で渡した数も数として読む
    def test_pitch_mm_accepts_numeric_string(self):
        self.assertAlmostEqual(mesh_tools.pitch_mm("10"), 2.54, places=9)

    # 目数 0 と負の目数は ValueError
    def test_pitch_mm_rejects_zero_and_negative(self):
        with self.assertRaises(ValueError):
            mesh_tools.pitch_mm(0)
        with self.assertRaises(ValueError):
            mesh_tools.pitch_mm(-5)

    # bool・文字列の非数・有限でない値は ValueError
    def test_pitch_mm_rejects_invalid_types(self):
        with self.assertRaises(ValueError):
            mesh_tools.pitch_mm(True)
        with self.assertRaises(ValueError):
            mesh_tools.pitch_mm("abc")
        with self.assertRaises(ValueError):
            mesh_tools.pitch_mm(float("inf"))
        with self.assertRaises(ValueError):
            mesh_tools.pitch_mm(float("nan"))
        with self.assertRaises(ValueError):
            mesh_tools.pitch_mm(None)

    # 目数 10・線 0.5 mm の内寸は 2.54 − 0.5 = 2.04 mm
    def test_opening_mm_normal(self):
        self.assertAlmostEqual(mesh_tools.opening_mm(10, 0.5), 2.04, places=9)

    # 線の太さ 0 のときは内寸がピッチに等しい（境界）
    def test_opening_mm_zero_wire_equals_pitch(self):
        self.assertAlmostEqual(mesh_tools.opening_mm(10, 0), 2.54, places=9)

    # 内寸がちょうど 0 になる場合は ValueError（境界）
    def test_opening_mm_zero_gap_rejected(self):
        with self.assertRaises(ValueError):
            mesh_tools.opening_mm(10, 2.54)

    # 線の太さがピッチを超えると内寸が負になるので ValueError
    def test_opening_mm_wire_larger_than_pitch_rejected(self):
        with self.assertRaises(ValueError):
            mesh_tools.opening_mm(10, 3.0)

    # 線の太さが負なら ValueError
    def test_opening_mm_negative_wire_rejected(self):
        with self.assertRaises(ValueError):
            mesh_tools.opening_mm(10, -0.1)

    # 目数が 0 以下なら ValueError
    def test_opening_mm_rejects_non_positive_mesh(self):
        with self.assertRaises(ValueError):
            mesh_tools.opening_mm(0, 0.5)
        with self.assertRaises(ValueError):
            mesh_tools.opening_mm(-1, 0.5)

    # 線の太さに bool や有限でない値を渡すと ValueError
    def test_opening_mm_rejects_invalid_wire(self):
        with self.assertRaises(ValueError):
            mesh_tools.opening_mm(10, False)
        with self.assertRaises(ValueError):
            mesh_tools.opening_mm(10, float("nan"))

    # 内寸 2.04 mm・線 0.5 mm なら目数 10 になる（小数第一位の切り上げ後も 10.0）
    def test_mesh_for_opening_round_trip(self):
        self.assertAlmostEqual(mesh_tools.mesh_for_opening(2.04, 0.5), 10.0, places=9)

    # 目数の切り上げは小数第一位で行い、目標の内寸を下回らない
    def test_mesh_for_opening_rounds_up_to_one_decimal(self):
        # 25.4 ÷ (1 + 0.5) = 16.9333… → 17.0
        self.assertAlmostEqual(mesh_tools.mesh_for_opening(1.0, 0.5), 17.0, places=9)
        # 25.4 ÷ (2 + 0.2) = 11.5454… → 11.6
        self.assertAlmostEqual(mesh_tools.mesh_for_opening(2.0, 0.2), 11.6, places=9)

    # 切り上げは厳密な目数との差が 0.1 未満で、厳密な目数以上になる
    def test_mesh_for_opening_round_up_bounds(self):
        target = 1.3
        wire = 0.2
        exact = 25.4 / (target + wire)
        n = mesh_tools.mesh_for_opening(target, wire)
        self.assertGreaterEqual(n, exact - 1e-9)
        self.assertLess(n - exact, 0.1)

    # 線の太さ 0 でも動く（境界）
    def test_mesh_for_opening_zero_wire(self):
        self.assertAlmostEqual(mesh_tools.mesh_for_opening(2.54, 0), 10.0, places=9)

    # 内寸が 0 以下は ValueError（境界を含む）
    def test_mesh_for_opening_rejects_non_positive_opening(self):
        with self.assertRaises(ValueError):
            mesh_tools.mesh_for_opening(0, 0.5)
        with self.assertRaises(ValueError):
            mesh_tools.mesh_for_opening(-1, 0.5)

    # 線の太さが負・非数・無限大は ValueError
    def test_mesh_for_opening_rejects_invalid_wire(self):
        with self.assertRaises(ValueError):
            mesh_tools.mesh_for_opening(2.0, -0.5)
        with self.assertRaises(ValueError):
            mesh_tools.mesh_for_opening(2.0, "x")
        with self.assertRaises(ValueError):
            mesh_tools.mesh_for_opening(2.0, math.inf)


if __name__ == "__main__":
    unittest.main()
