import json
import unittest

from neo_data_empty_ratio_check import neo_data_empty_ratio_check


class NeoDataEmptyRatioCheckTest(unittest.TestCase):
    # 正常系: 空の行数が全行数以下なら ok、超えたら問題
    def test_ok_and_problem(self):
        self.assertEqual(neo_data_empty_ratio_check(0, 10), {"ok": True, "problems": []})
        self.assertEqual(neo_data_empty_ratio_check(10, 10), {"ok": True, "problems": []})
        self.assertEqual(
            neo_data_empty_ratio_check(11, 10),
            {"ok": False, "problems": ["空の行の割合が多い"]},
        )

    # 境界: 全行数ちょうどは ok、1 行超えると問題。全行数 1 が最小
    def test_boundary(self):
        self.assertTrue(neo_data_empty_ratio_check(5, 5)["ok"])
        self.assertFalse(neo_data_empty_ratio_check(6, 5)["ok"])
        self.assertTrue(neo_data_empty_ratio_check(1, 1)["ok"])
        self.assertFalse(neo_data_empty_ratio_check(2, 1)["ok"])

    # 型エラー: bool・float・文字列は TypeError（両引数とも）
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_empty_ratio_check(True, 10)
        with self.assertRaises(TypeError):
            neo_data_empty_ratio_check(1.0, 10)
        with self.assertRaises(TypeError):
            neo_data_empty_ratio_check(1, "10")
        with self.assertRaises(TypeError):
            neo_data_empty_ratio_check(1, False)

    # 範囲外: 空の行数が負、全行数が 0 以下は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_empty_ratio_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_data_empty_ratio_check(0, 0)

    # 補足: 公開関数直前の JSON 風コメントが json.loads で読める
    def test_comment_is_json(self):
        import pathlib

        src = pathlib.Path(__file__).with_name("neo_data_empty_ratio_check.py").read_text(encoding="utf-8")
        line = next(x for x in src.splitlines() if x.startswith("# {"))
        self.assertIn("責務", json.loads(line.lstrip("#").strip()))


if __name__ == "__main__":
    unittest.main()
