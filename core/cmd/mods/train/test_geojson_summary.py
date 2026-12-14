# GeoJSON 要約の試験: 点・線・面の件数、経度と緯度の範囲、プロパティ名、JSON でない入力と形の違う入力の拒否。
# {"責務":{"GeoJSONSummaryTest":"summarize が件数・範囲・プロパティ名を正しく返し、不正な入力を ValueError にすることを確かめる"},
#  "処理":["点・線・面を含む FeatureCollection の集計を確かめる","単一の Feature・ジオメトリ・GeometryCollection を確かめる","JSON でない入力・形の違う入力の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geojson_summary  # noqa: E402


SAMPLE = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [139.7, 35.6]},
         "properties": {"name": "A"}},
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [139.8, 35.5]},
         "properties": {"name": "B", "pop": 3}},
        {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[139.0, 35.0], [140.0, 36.0]]},
         "properties": {"name": "L"}},
        {"type": "Feature", "geometry": {"type": "Polygon",
                                         "coordinates": [[[138, 34], [141, 34], [141, 37], [138, 34]]]},
         "properties": {"area": 1}},
    ],
}


class GeoJSONSummaryTest(unittest.TestCase):
    # {"責務":{"GeoJSONSummaryTest":"GeoJSON 要約の試験"},"処理":["正常系の集計を確かめる","不正な入力の拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_counts_points_lines_polygons(self):
        # {"責務":{"test_counts_points_lines_polygons":"点・線・面の件数と総数を確かめる"},"処理":["FeatureCollection の件数を比べる"],"引数":[],"戻り値":[],"副作用":{}}
        res = geojson_summary.summarize(json.dumps(SAMPLE))
        self.assertEqual(res["counts"], {"LineString": 1, "Point": 2, "Polygon": 1})
        self.assertEqual(res["total"], 4)

    def test_ranges_of_longitude_and_latitude(self):
        # {"責務":{"test_ranges_of_longitude_and_latitude":"経度と緯度の最小・最大を確かめる"},"処理":["全位置の範囲を比べる"],"引数":[],"戻り値":[],"副作用":{}}
        res = geojson_summary.summarize(json.dumps(SAMPLE))
        self.assertEqual(res["lon"], {"min": 138, "max": 141})
        self.assertEqual(res["lat"], {"min": 34, "max": 37})

    def test_property_names_are_sorted_and_unique(self):
        # {"責務":{"test_property_names_are_sorted_and_unique":"プロパティ名の一覧が重複なく昇順であることを確かめる"},"処理":["名前の一覧を比べる"],"引数":[],"戻り値":[],"副作用":{}}
        res = geojson_summary.summarize(json.dumps(SAMPLE))
        self.assertEqual(res["properties"], ["area", "name", "pop"])

    def test_single_feature_and_bare_geometry(self):
        # {"責務":{"test_single_feature_and_bare_geometry":"単一の Feature とジオメトリだけの入力を確かめる"},"処理":["Feature の件数を確かめる","ジオメトリだけの入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        feat = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [1, 2]},
                "properties": {"k": 1}}
        res = geojson_summary.summarize(json.dumps(feat))
        self.assertEqual(res["counts"], {"Point": 1})
        self.assertEqual(res["properties"], ["k"])
        bare = geojson_summary.summarize('{"type": "MultiPoint", "coordinates": [[1, 2], [3, 4]]}')
        self.assertEqual(bare["total"], 1)
        self.assertEqual(bare["lon"], {"min": 1, "max": 3})

    def test_null_geometry_and_empty_collection(self):
        # {"責務":{"test_null_geometry_and_empty_collection":"geometry が null の Feature と空の FeatureCollection を確かめる"},"処理":["件数に入らないことを確かめる","範囲が None になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        text = '{"type": "FeatureCollection", "features": [{"type": "Feature", "geometry": null, "properties": null}]}'
        res = geojson_summary.summarize(text)
        self.assertEqual(res["counts"], {})
        self.assertEqual(res["total"], 0)
        self.assertIsNone(res["lon"])
        self.assertIsNone(res["lat"])
        self.assertEqual(res["properties"], [])

    def test_geometry_collection_members_are_counted(self):
        # {"責務":{"test_geometry_collection_members_are_counted":"GeometryCollection の中の各ジオメトリを数えることを確かめる"},"処理":["中の点と線の件数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        text = ('{"type": "GeometryCollection", "geometries": ['
                '{"type": "Point", "coordinates": [5, 6]},'
                '{"type": "LineString", "coordinates": [[0, 0], [9, 1]]}]}')
        res = geojson_summary.summarize(text)
        self.assertEqual(res["counts"], {"LineString": 1, "Point": 1})
        self.assertEqual(res["lon"], {"min": 0, "max": 9})

    def test_rejects_non_json(self):
        # {"責務":{"test_rejects_non_json":"JSON でない入力と NaN を ValueError にすることを確かめる"},"処理":["壊れた JSON を拒否する","NaN を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            geojson_summary.summarize("これは JSON ではありません")
        with self.assertRaises(ValueError):
            geojson_summary.summarize('{"type": "Point", "coordinates": [NaN, 1]}')
        with self.assertRaises(ValueError):
            geojson_summary.summarize(None)

    def test_rejects_unknown_top_level_type(self):
        # {"責務":{"test_rejects_unknown_top_level_type":"GeoJSON の種類以外の type を拒否することを確かめる"},"処理":["未知の type と辞書以外の JSON を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            geojson_summary.summarize('{"type": "Topology", "arcs": []}')
        with self.assertRaises(ValueError):
            geojson_summary.summarize('[1, 2, 3]')

    def test_rejects_wrong_shapes(self):
        # {"責務":{"test_rejects_wrong_shapes":"座標の深さや要素の形が違う入力を拒否することを確かめる"},"処理":["features が配列でない場合を拒否する","Feature でない要素を拒否する","座標の深さが違う場合を拒否する","位置が数でない場合を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad = [
            '{"type": "FeatureCollection", "features": {}}',
            '{"type": "FeatureCollection", "features": [{"type": "Point", "coordinates": [1, 2]}]}',
            '{"type": "Point", "coordinates": [[1, 2]]}',
            '{"type": "LineString", "coordinates": [1, 2]}',
            '{"type": "Point", "coordinates": ["a", "b"]}',
            '{"type": "Point", "coordinates": [1]}',
            '{"type": "Point", "coordinates": [true, 2]}',
            '{"type": "Feature", "geometry": {"type": "Foo", "coordinates": []}, "properties": {}}',
            '{"type": "Feature", "geometry": null, "properties": [1]}',
        ]
        for text in bad:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    geojson_summary.summarize(text)


if __name__ == "__main__":
    unittest.main()
