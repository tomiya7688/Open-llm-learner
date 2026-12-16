# handbell_pitch_order（U5014）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ベルの振り分け、同じ音が続く時の扱い、組の上限、入力の検査を試験する"}}
import unittest

from handbell_pitch_order import handbell_pitch_order


class HandbellPitchOrderTest(unittest.TestCase):
    # {"責務":{"HandbellPitchOrderTest":"handbell_pitch_order の振り分けと拒否する入力を試験する"}}

    # 試験名: 同じ音が続く時は、直前とは別のベルに振られる
    def test_repeated_pitch_uses_different_bell(self):
        result = handbell_pitch_order(["C", "C", "D"])
        self.assertEqual(result["ベルの番号"], [1, 2, 3])
        self.assertEqual(result["ベルの数"], 3)
        self.assertEqual(result["ベルの音"], {1: "C", 2: "C", 3: "D"})

    # 試験名: 違う音が続く時は一つの組に入り、ベルは音ごとに一つ
    def test_distinct_pitches_form_one_group(self):
        result = handbell_pitch_order(["C", "D", "E"])
        self.assertEqual(result["組"], [[0, 1, 2]])
        self.assertEqual(result["組の数"], 1)

    # 試験名: 同じベルは一つの組に二度入らない
    def test_no_bell_repeats_within_group(self):
        notes = ["C", "C", "C", "C", "D", "E", "F", "G"]
        result = handbell_pitch_order(notes)
        for group in result["組"]:
            bells = [result["ベルの番号"][i] for i in group]
            self.assertEqual(len(bells), len(set(bells)))

    # 試験名: 一組の音の数は最大八つまでになる
    def test_group_size_at_most_eight(self):
        notes = ["C", "D", "E", "F", "G", "A", "B"] * 3
        result = handbell_pitch_order(notes)
        for group in result["組"]:
            self.assertLessEqual(len(group), 8)
        # 全ての音がどこかの組に一度ずつ入る
        flat = sorted(i for group in result["組"] for i in group)
        self.assertEqual(flat, list(range(len(notes))))

    # 試験名: 空の列は、ベルも組も無い結果を返す
    def test_empty_notes(self):
        result = handbell_pitch_order([])
        self.assertEqual(result["ベルの番号"], [])
        self.assertEqual(result["組"], [])
        self.assertEqual(result["組の数"], 0)
        self.assertEqual(result["ベルの数"], 0)

    # 試験名: 結果の単位（組）と、キーの形を確かめる
    def test_unit_and_keys(self):
        result = handbell_pitch_order(["A"])
        self.assertEqual(
            sorted(result.keys()),
            sorted(["ベルの番号", "組", "組の数", "ベルの数", "ベルの音"]),
        )
        self.assertIsInstance(result["組の数"], int)

    # 試験名: 音名でない要素、または音の列でない入力は拒否する
    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            handbell_pitch_order(["C#"])
        with self.assertRaises(ValueError):
            handbell_pitch_order(["H"])
        with self.assertRaises(ValueError):
            handbell_pitch_order([1, 2])
        with self.assertRaises(ValueError):
            handbell_pitch_order("CDE")


if __name__ == "__main__":
    unittest.main()
