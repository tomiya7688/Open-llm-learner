# 注釈の配置（annotation_layout）の試験。標準ライブラリの unittest だけを使う。
import math
import unittest

from annotation_layout import MAX_SHIFTS, layout_annotations


# {"責務":{"AnnotationLayoutTest":"注釈の配置の正しい結果と拒否条件を確かめる"},
#  "処理":["単独の配置・画面外への寄せ・重なりの回避・上限超えを確かめる","各拒否条件が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
class AnnotationLayoutTest(unittest.TestCase):

    # 単独の注釈は、印の右下にそのまま置かれる
    def test_single_annotation_placed_at_mark(self):
        out = layout_annotations(1000, 1000, [{"id": "a", "x": 100, "y": 100, "w": 10, "h": 10}])
        self.assertEqual(out, [{"id": "a", "x": 100.0, "y": 100.0, "placed": True}])

    # 空の列は空の結果になる
    def test_empty_list(self):
        self.assertEqual(layout_annotations(100, 100, []), [])

    # 右端を超える枠は、画面の右端に収まるよう左へ寄せる
    def test_clamp_right_edge(self):
        out = layout_annotations(1000, 1000, [{"id": "a", "x": 995, "y": 10, "w": 10, "h": 10}])
        self.assertEqual(out[0]["x"], 990.0)
        self.assertTrue(out[0]["placed"])

    # 下端を超える枠は、画面の下端に収まるよう上へ寄せる
    def test_clamp_bottom_edge(self):
        out = layout_annotations(1000, 1000, [{"id": "a", "x": 10, "y": 995, "w": 10, "h": 10}])
        self.assertEqual(out[0]["y"], 990.0)
        self.assertTrue(out[0]["placed"])

    # 負の位置の印は 0 へ寄せる
    def test_clamp_negative_to_zero(self):
        out = layout_annotations(1000, 1000, [{"id": "a", "x": -5, "y": -7, "w": 10, "h": 10}])
        self.assertEqual((out[0]["x"], out[0]["y"]), (0.0, 0.0))
        self.assertTrue(out[0]["placed"])

    # 画面より大きい枠は、左上の 0 に置く
    def test_box_larger_than_screen_goes_to_origin(self):
        out = layout_annotations(100, 100, [{"id": "a", "x": 50, "y": 50, "w": 200, "h": 200}])
        self.assertEqual((out[0]["x"], out[0]["y"]), (0.0, 0.0))
        self.assertTrue(out[0]["placed"])

    # 重なる二つ目は、高さ分だけ下へずらされる
    def test_overlap_shifts_down_by_height(self):
        out = layout_annotations(1000, 1000, [
            {"id": "a", "x": 50, "y": 50, "w": 20, "h": 10},
            {"id": "b", "x": 50, "y": 50, "w": 20, "h": 10},
        ])
        self.assertEqual((out[0]["x"], out[0]["y"]), (50.0, 50.0))
        self.assertEqual((out[1]["x"], out[1]["y"]), (50.0, 60.0))
        self.assertTrue(out[1]["placed"])

    # 辺が接するだけの枠は重なりとみなさず、ずらさない
    def test_touching_edges_do_not_overlap(self):
        out = layout_annotations(1000, 1000, [
            {"id": "a", "x": 0, "y": 0, "w": 10, "h": 10},
            {"id": "b", "x": 10, "y": 0, "w": 10, "h": 10},
        ])
        self.assertEqual((out[1]["x"], out[1]["y"]), (10.0, 0.0))

    # 出力は入力の順を保つ
    def test_output_keeps_input_order(self):
        out = layout_annotations(1000, 1000, [
            {"id": "z", "x": 500, "y": 500, "w": 5, "h": 5},
            {"id": "m", "x": 10, "y": 10, "w": 5, "h": 5},
        ])
        self.assertEqual([o["id"] for o in out], ["z", "m"])

    # 高さ分ずらしても重なりが解消しない場合は、100 回ずらした後に配置しない
    def test_unplaceable_keeps_mark_position(self):
        # 幅 10、高さ 101 の既置の枠が (0,0) から下へ広がり、ずらしても抜けられない
        blocker = {"id": "a", "x": 0, "y": 0, "w": 10, "h": 101}
        target = {"id": "b", "x": 0, "y": 0, "w": 5, "h": 1}
        out = layout_annotations(1000, 1000, [blocker, target])
        self.assertEqual(out[1], {"id": "b", "x": 0.0, "y": 0.0, "placed": False})
        self.assertTrue(out[0]["placed"])

    # ちょうど上限の回数で抜けられる場合は配置される
    def test_exactly_max_shifts_still_placed(self):
        # 既置の枠は y 0〜99 を覆う。y=100 へ 100 回目のずらしで抜けられる
        blocker = {"id": "a", "x": 0, "y": 0, "w": 10, "h": MAX_SHIFTS}
        target = {"id": "b", "x": 0, "y": 0, "w": 5, "h": 1}
        out = layout_annotations(1000, 1000, [blocker, target])
        self.assertEqual(out[1], {"id": "b", "x": 0.0, "y": float(MAX_SHIFTS), "placed": True})

    # 上限を一回超えると配置されない
    def test_one_over_max_shifts_is_unplaced(self):
        blocker = {"id": "a", "x": 0, "y": 0, "w": 10, "h": MAX_SHIFTS + 1}
        target = {"id": "b", "x": 0, "y": 0, "w": 5, "h": 1}
        out = layout_annotations(1000, 1000, [blocker, target])
        self.assertFalse(out[1]["placed"])
        self.assertEqual((out[1]["x"], out[1]["y"]), (0.0, 0.0))

    # 配置できなかった注釈は既置の枠として扱われない
    def test_unplaced_box_does_not_block_others(self):
        blocker = {"id": "a", "x": 0, "y": 0, "w": 10, "h": 1000}
        stuck = {"id": "b", "x": 0, "y": 0, "w": 5, "h": 1}
        free = {"id": "c", "x": 500, "y": 500, "w": 5, "h": 5}
        out = layout_annotations(1000, 1000, [blocker, stuck, free])
        self.assertFalse(out[1]["placed"])
        self.assertEqual((out[2]["x"], out[2]["y"], out[2]["placed"]), (500.0, 500.0, True))

    # 幅・高さが正でない場合は拒否する
    def test_reject_non_positive_size(self):
        ann = [{"id": "a", "x": 0, "y": 0, "w": 1, "h": 1}]
        for w, h in [(0, 10), (-1, 10), (10, 0), (10, -3)]:
            with self.subTest(w=w, h=h), self.assertRaises(ValueError):
                layout_annotations(w, h, ann)

    # 幅・高さが有限の数でない場合は拒否する
    def test_reject_non_finite_screen_size(self):
        ann = []
        for w, h in [(float("nan"), 10), (10, float("nan")), (float("inf"), 10), (10, float("-inf"))]:
            with self.subTest(w=w, h=h), self.assertRaises(ValueError):
                layout_annotations(w, h, ann)

    # 幅・高さに bool を渡した場合は拒否する
    def test_reject_bool_screen_size(self):
        with self.assertRaises(ValueError):
            layout_annotations(True, 10, [])
        with self.assertRaises(ValueError):
            layout_annotations(10, False, [])

    # 幅・高さが数でない場合は拒否する
    def test_reject_non_number_screen_size(self):
        with self.assertRaises(ValueError):
            layout_annotations("10", 10, [])
        with self.assertRaises(ValueError):
            layout_annotations(10, None, [])

    # id が空・文字列でない場合は拒否する
    def test_reject_bad_id(self):
        for bad in ["", None, 3]:
            with self.subTest(id=bad), self.assertRaises(ValueError):
                layout_annotations(100, 100, [{"id": bad, "x": 0, "y": 0, "w": 1, "h": 1}])

    # id が重複する場合は拒否する
    def test_reject_duplicate_id(self):
        ann = [
            {"id": "a", "x": 0, "y": 0, "w": 1, "h": 1},
            {"id": "a", "x": 5, "y": 5, "w": 1, "h": 1},
        ]
        with self.assertRaises(ValueError):
            layout_annotations(100, 100, ann)

    # 位置が NaN・無限大の場合は拒否する
    def test_reject_non_finite_position(self):
        for key, val in [("x", float("nan")), ("y", float("inf")), ("x", float("-inf"))]:
            ann = {"id": "a", "x": 0, "y": 0, "w": 1, "h": 1}
            ann[key] = val
            with self.subTest(key=key, val=val), self.assertRaises(ValueError):
                layout_annotations(100, 100, [ann])

    # 位置に bool を渡した場合は拒否する
    def test_reject_bool_position(self):
        with self.assertRaises(ValueError):
            layout_annotations(100, 100, [{"id": "a", "x": True, "y": 0, "w": 1, "h": 1}])

    # 枠の大きさが正の有限の数でない場合は拒否する
    def test_reject_bad_box_size(self):
        bad_sizes = [(0, 1), (-1, 1), (1, 0), (float("nan"), 1), (1, float("inf")), (False, 1)]
        for w, h in bad_sizes:
            with self.subTest(w=w, h=h), self.assertRaises(ValueError):
                layout_annotations(100, 100, [{"id": "a", "x": 0, "y": 0, "w": w, "h": h}])

    # 注釈が dict でない場合、または列でない場合は拒否する
    def test_reject_bad_annotation_shape(self):
        with self.assertRaises(ValueError):
            layout_annotations(100, 100, [["a", 0, 0, 1, 1]])
        with self.assertRaises(ValueError):
            layout_annotations(100, 100, "abc")

    # 必須の項目が欠けている場合は拒否する
    def test_reject_missing_key(self):
        with self.assertRaises(ValueError):
            layout_annotations(100, 100, [{"id": "a", "x": 0, "y": 0, "w": 1}])


if __name__ == "__main__":
    unittest.main()
