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

    # 画面とちょうど同じ大きさの枠は、左上の 0 に収まって配置される
    # {"責務":{"test_exact_fit_box_stays_at_origin":"画面と同じ大きさの枠が (0,0) に配置されることを確かめる"}}
    def test_exact_fit_box_stays_at_origin(self):
        out = layout_annotations(1000, 1000, [{"id": "a", "x": 0, "y": 0, "w": 1000, "h": 1000}])
        self.assertEqual(out, [{"id": "a", "x": 0.0, "y": 0.0, "placed": True}])

    # 右端にちょうど接する枠は、寄せ直されずにそのまま置かれる
    # {"責務":{"test_flush_with_right_edge_not_moved":"右端にちょうど接する枠が動かないことを確かめる"}}
    def test_flush_with_right_edge_not_moved(self):
        out = layout_annotations(1000, 1000, [{"id": "a", "x": 990, "y": 10, "w": 10, "h": 10}])
        self.assertEqual(out[0]["x"], 990.0)

    # 三つの枠が重なる場合は、高さ分ずつ下へ積み上がる
    # {"責務":{"test_three_overlaps_stack_by_height":"重なる三つの注釈が高さ分ずつ下に積まれることを確かめる"}}
    def test_three_overlaps_stack_by_height(self):
        ann = [{"id": k, "x": 0, "y": 0, "w": 10, "h": 10} for k in ["a", "b", "c"]]
        out = layout_annotations(1000, 1000, ann)
        self.assertEqual([o["y"] for o in out], [0.0, 10.0, 20.0])
        self.assertTrue(all(o["placed"] for o in out))

    # 一部だけ重なる場合も、ずらす量は高さ分の全量になることを確かめる
    # {"責務":{"test_partial_overlap_shifts_by_full_height":"一部が重なる枠が、高さ分まるごと下へずれることを確かめる"}}
    def test_partial_overlap_shifts_by_full_height(self):
        out = layout_annotations(1000, 1000, [
            {"id": "a", "x": 0, "y": 0, "w": 10, "h": 10},
            {"id": "b", "x": 5, "y": 5, "w": 10, "h": 10},
        ])
        self.assertEqual((out[1]["x"], out[1]["y"]), (5.0, 15.0))

    # 横が重なっていても縦が接するだけなら、ずらさない
    # {"責務":{"test_x_overlap_with_touching_y_not_shifted":"横が重なり縦が接するだけの枠をずらさないことを確かめる"}}
    def test_x_overlap_with_touching_y_not_shifted(self):
        out = layout_annotations(1000, 1000, [
            {"id": "a", "x": 0, "y": 0, "w": 10, "h": 10},
            {"id": "b", "x": 5, "y": 10, "w": 10, "h": 10},
        ])
        self.assertEqual((out[1]["x"], out[1]["y"], out[1]["placed"]), (5.0, 10.0, True))

    # 下端で寄せられて動けなくなった枠は、上限まで試して配置されない
    # {"責務":{"test_bottom_clamp_stuck_becomes_unplaced":"下端で寄せ直されて重なりが解けない枠が未配置になることを確かめる"}}
    def test_bottom_clamp_stuck_becomes_unplaced(self):
        ann = [
            {"id": "a", "x": 0, "y": 90, "w": 10, "h": 10},
            {"id": "b", "x": 0, "y": 90, "w": 10, "h": 10},
        ]
        out = layout_annotations(100, 100, ann)
        self.assertTrue(out[0]["placed"])
        self.assertEqual(out[1], {"id": "b", "x": 0.0, "y": 90.0, "placed": False})

    # 整数で渡した座標も、結果は float で返ることを確かめる
    # {"責務":{"test_int_coordinates_return_float":"整数の座標と大きさでも結果の座標が float になることを確かめる"}}
    def test_int_coordinates_return_float(self):
        out = layout_annotations(100, 100, [{"id": "a", "x": 3, "y": 4, "w": 1, "h": 1}])
        self.assertIsInstance(out[0]["x"], float)
        self.assertIsInstance(out[0]["y"], float)

    # 未配置の注釈は、負の印の位置もそのままの値で返る
    # {"責務":{"test_unplaced_negative_mark_keeps_raw_value":"未配置の注釈が寄せ前の印の座標を返すことを確かめる"}}
    def test_unplaced_negative_mark_keeps_raw_value(self):
        blocker = {"id": "a", "x": 0, "y": 0, "w": 1000, "h": 1000}
        target = {"id": "b", "x": -5, "y": 0, "w": 5, "h": 1}
        out = layout_annotations(1000, 1000, [blocker, target])
        self.assertEqual(out[1], {"id": "b", "x": -5.0, "y": 0.0, "placed": False})

    # 元の入力がタプルでも、配置の結果は同じになることを確かめる
    # {"責務":{"test_tuple_annotations_accepted":"注釈の列としてタプルを渡せることを確かめる"}}
    def test_tuple_annotations_accepted(self):
        out = layout_annotations(100, 100, ({"id": "a", "x": 1, "y": 1, "w": 1, "h": 1},))
        self.assertEqual(out, [{"id": "a", "x": 1.0, "y": 1.0, "placed": True}])

    # 後ろの一件が不正なら、先頭が正しくても全体を拒否することを確かめる
    # {"責務":{"test_invalid_later_item_rejects_all":"後ろの注釈が不正なら全件を拒否することを確かめる"}}
    def test_invalid_later_item_rejects_all(self):
        ann = [
            {"id": "a", "x": 0, "y": 0, "w": 1, "h": 1},
            {"id": "b", "x": 0, "y": 0, "w": 0, "h": 1},
        ]
        with self.assertRaises(ValueError):
            layout_annotations(100, 100, ann)

    # 非常に大きい画面でも正しく配置されることを確かめる
    # {"責務":{"test_huge_screen_accepted":"大きい画面の幅と高さでも配置できることを確かめる"}}
    def test_huge_screen_accepted(self):
        out = layout_annotations(1e9, 1e9, [{"id": "a", "x": 1e8, "y": 1e8, "w": 1, "h": 1}])
        self.assertEqual(out[0], {"id": "a", "x": 1e8, "y": 1e8, "placed": True})

    # 枠の幅が負の無限大なら拒否する
    # {"責務":{"test_negative_infinite_box_width_rejected":"枠の幅が負の無限大のとき拒否することを確かめる"}}
    def test_negative_infinite_box_width_rejected(self):
        with self.assertRaises(ValueError):
            layout_annotations(100, 100, [{"id": "a", "x": 0, "y": 0, "w": float("-inf"), "h": 1}])


if __name__ == "__main__":
    unittest.main()
