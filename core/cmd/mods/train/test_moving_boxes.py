#!/usr/bin/env python3
# 段ボール一覧（moving_boxes）の試験: 箱順・部屋順の並び、重複・空文字・欠落の拒否。
# {"責務":{"MovingBoxesTest":"moving_boxes の一覧が設計どおりで、不正な入力を ValueError にすることを確かめる"},
#  "処理":["箱順と部屋順の並びを確かめる","重複・空文字・欠落を拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moving_boxes  # noqa: E402


def _row(box, room, contents):
    # {"責務":"試験用の段ボールの行を作る","処理":["box・room・contents の dict を返す"],"引数":{"box":"箱番号","room":"部屋","contents":"中身"},"戻り値":{"dict":"行"},"副作用":{}}
    return {"box": box, "room": room, "contents": contents}


class MovingBoxesTest(unittest.TestCase):
    # {"責務":{"MovingBoxesTest":"段ボール一覧の試験"},"処理":["一覧の並びと拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_by_box_and_by_room(self):
        # {"責務":{"test_by_box_and_by_room":"箱順と部屋順（部屋内の箱も昇順）が正しいことを確かめる"},"処理":["3 箱 2 部屋の一覧を並べて確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            _row("B2", "kitchen", "cups"),
            _row("A1", "living", "books"),
            _row("B1", "kitchen", "pans"),
        ]
        result = moving_boxes.box_listing(rows)
        self.assertEqual([r["box"] for r in result["by_box"]], ["A1", "B1", "B2"])
        self.assertEqual(result["by_box"][1], {"box": "B1", "room": "kitchen", "contents": "pans"})
        self.assertEqual(list(result["by_room"].keys()), ["kitchen", "living"])
        self.assertEqual(result["by_room"], {"kitchen": ["B1", "B2"], "living": ["A1"]})

    def test_empty_rows(self):
        # {"責務":{"test_empty_rows":"行が空の場合に空の一覧が返ることを確かめる"},"処理":["空の list を渡して確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(moving_boxes.box_listing([]), {"by_box": [], "by_room": {}})

    def test_input_not_mutated(self):
        # {"責務":{"test_input_not_mutated":"入力の行が書き換わらないことを確かめる"},"処理":["並べ替え後も入力の順序を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [_row("B", "x", "y"), _row("A", "x", "z")]
        moving_boxes.box_listing(rows)
        self.assertEqual([r["box"] for r in rows], ["B", "A"])

    def test_duplicate_box_raises(self):
        # {"責務":{"test_duplicate_box_raises":"同じ箱番号が ValueError になることを確かめる"},"処理":["同じ箱番号の 2 行を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            moving_boxes.box_listing([_row("A1", "x", "y"), _row("A1", "z", "w")])

    def test_empty_string_raises(self):
        # {"責務":{"test_empty_string_raises":"空文字（空白だけを含む）の項目が ValueError になることを確かめる"},"処理":["box・room・contents の空と空白を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad_rows = [
            _row("", "x", "y"),
            _row("A1", "  ", "y"),
            _row("A1", "x", ""),
        ]
        for bad in bad_rows:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    moving_boxes.box_listing([bad])

    def test_missing_field_raises(self):
        # {"責務":{"test_missing_field_raises":"項目の欠けた行と dict でない行が ValueError になることを確かめる"},"処理":["欠けた行と文字列の行を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            moving_boxes.box_listing([{"box": "A1", "room": "x"}])
        with self.assertRaises(ValueError):
            moving_boxes.box_listing(["A1"])


if __name__ == "__main__":
    unittest.main()
