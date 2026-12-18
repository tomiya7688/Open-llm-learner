# neo_train_offload_check（U9412）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_train_offload_check import neo_train_offload_check


class NeoTrainOffloadCheckTest(unittest.TestCase):
    # none・cpu・disk は ok、それ以外は problems に入ることを試験する

    # 試験名: 3 つの方式は ok
    def test_known_modes_are_ok(self):
        for mode in ("none", "cpu", "disk"):
            with self.subTest(mode=mode):
                self.assertEqual(neo_train_offload_check(mode), {"ok": True, "problems": []})

    # 試験名: 定義にない文字列は ok が false で problems に 1 件入る
    def test_unknown_mode_adds_problem(self):
        result = neo_train_offload_check("gpu")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: 文字列以外は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_train_offload_check(None)
        with self.assertRaises(TypeError):
            neo_train_offload_check(True)


if __name__ == "__main__":
    unittest.main()
