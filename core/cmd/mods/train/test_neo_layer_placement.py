# neo_layer_placement の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_layer_placement import place_layers


# {"責務":{"PlaceLayersTest":"place_layers の振り分けと不正・空の入力を確かめる"},
#  "処理":["使う順に VRAM・RAM・ストレージへ振り分けられることを確かめる","残り容量が量の分だけ減ることを確かめる","空の層や不正な使う順・容量・量が正しく扱われることを確かめる"]}
class PlaceLayersTest(unittest.TestCase):
    # 正常: VRAM に入る層、RAM に入る層、ストレージに置く層に分かれる
    def test_places_in_vram_then_ram_then_storage(self):
        result = place_layers([100, 50, 80], vram_bytes=120, ram_bytes=60, use_order=[0, 1, 2])
        self.assertEqual(result, {"vram": [0], "ram": [1], "storage": [2]})

    # 正常: 使う順が変わると、置き先も変わる（先の 50 が VRAM に入り、100 と 80 は RAM に入らずストレージ）
    def test_use_order_changes_placement(self):
        result = place_layers([100, 50, 80], vram_bytes=120, ram_bytes=60, use_order=[1, 0, 2])
        self.assertEqual(result, {"vram": [1], "ram": [], "storage": [0, 2]})

    # 正常: 量が 0 の層は VRAM の残りに関係なく VRAM に置く
    def test_zero_size_layer_goes_to_vram(self):
        result = place_layers([0, 10], vram_bytes=0, ram_bytes=0, use_order=[1, 0])
        self.assertEqual(result, {"vram": [0], "ram": [], "storage": [1]})

    # 空: 層が 0 個なら、3 つの配列はすべて空
    def test_empty_layers_give_empty_lists(self):
        result = place_layers([], vram_bytes=10, ram_bytes=10, use_order=[])
        self.assertEqual(result, {"vram": [], "ram": [], "storage": []})

    # 不正: use_order が添字の並べ替えでなければ ValueError（重複、長さの違い、範囲外）
    def test_invalid_use_order_raises_value_error(self):
        with self.assertRaises(ValueError):
            place_layers([1, 2, 3], 10, 10, [0, 0, 2])
        with self.assertRaises(ValueError):
            place_layers([1, 2, 3], 10, 10, [0, 1])
        with self.assertRaises(ValueError):
            place_layers([1, 2], 10, 10, [0, 5])

    # 不正: 負の量や負の容量は ValueError
    def test_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            place_layers([-1], 10, 10, [0])
        with self.assertRaises(ValueError):
            place_layers([1], -10, 10, [0])
        with self.assertRaises(ValueError):
            place_layers([1], 10, -10, [0])

    # 不正: 配列でない入力や整数でない容量は TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            place_layers((1, 2), 10, 10, [0, 1])
        with self.assertRaises(TypeError):
            place_layers([1], 10.0, 10, [0])
        with self.assertRaises(TypeError):
            place_layers([1], 10, 10, "0")


if __name__ == "__main__":
    unittest.main()
