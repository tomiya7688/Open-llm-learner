#!/usr/bin/env python3
# 半田付けの温度と時間の試験: 温度の段・厚さに応じた時間・単位と表示・不正な入力の拒否を確かめる。
# {"責務":{"TestSolderJointTime":"solder_joint_time が部品の種類と厚さから温度と時間を返し、不正な入力を拒否することを確かめる"},"処理":["部品の種類ごとの温度を確かめる","厚さが大きいほど時間が長いことを確かめる","単位と表示の形を確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import solder_joint_time  # noqa: E402


class TestSolderJointTime(unittest.TestCase):
    # {"責務":{"TestSolderJointTime":"半田付けの温度と時間の試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_temperature_depends_on_part_type(self):
        # 部品の種類ごとに温度の段が決まる（chip 320、lead 350、large 380 度）
        self.assertEqual(solder_joint_time.solder_joint_time("chip", 1.0)["temperature_c"], 320)
        self.assertEqual(solder_joint_time.solder_joint_time("lead", 1.0)["temperature_c"], 350)
        self.assertEqual(solder_joint_time.solder_joint_time("large", 1.0)["temperature_c"], 380)

    def test_seconds_increase_with_thickness(self):
        # 基本 2 秒に厚さ 1 mm あたり 1.5 秒を足し、切り上げで整数秒にする
        self.assertEqual(solder_joint_time.solder_joint_time("chip", 1.0)["seconds"], 4)
        self.assertEqual(solder_joint_time.solder_joint_time("chip", 2.0)["seconds"], 5)
        self.assertEqual(solder_joint_time.solder_joint_time("chip", 10.0)["seconds"], 17)
        # 厚さが大きいほど時間は長くなる
        thin = solder_joint_time.solder_joint_time("lead", 0.5)["seconds"]
        thick = solder_joint_time.solder_joint_time("lead", 5.0)["seconds"]
        self.assertLess(thin, thick)

    def test_unit_and_display_form(self):
        # 温度は度、時間は秒の整数で返り、表示は決まった形になる
        result = solder_joint_time.solder_joint_time("lead", 2.0)
        self.assertIsInstance(result["temperature_c"], int)
        self.assertIsInstance(result["seconds"], int)
        self.assertEqual(result["display"], "こて先 350 度・一か所 5 秒")

    def test_invalid_input_raises_value_error(self):
        # 未知の部品、範囲外の厚さ、真偽値・文字列の厚さは拒否する
        cases = [
            ("unknown", 1.0),
            ("chip", 0.0),
            ("chip", 10.5),
            ("chip", -1.0),
            ("chip", True),
            ("chip", "1.0"),
        ]
        for part_type, thickness in cases:
            with self.subTest(part_type=part_type, thickness=thickness):
                with self.assertRaises(ValueError):
                    solder_joint_time.solder_joint_time(part_type, thickness)


if __name__ == "__main__":
    unittest.main()
