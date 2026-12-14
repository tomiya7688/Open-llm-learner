# 補助機能の op（U1911）の試験。九つの op の正常系、未知の op の拒否、引数の型違いの拒否（error つきの 400）を確かめる。
# {"責務":{"test_utility_ops":"補助機能の op を部品の関数の結果と、学習の要求の入口（許可リスト・POST /ops/<名前>）の両方で確かめる"},
#  "処理":["九つの op を直接呼び、結果の辞書の形を確かめる","引数の型違いと不正な値が trainer.InputError（ValueError の派生）になることを確かめる","許可リストに九つの名前があり、未知の名前が 404 になることを確かめる","型違いの要求が 400 と error の辞書で返ることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダだけ"}}
import base64
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402
import package  # noqa: E402
import serve_main  # noqa: E402
import exif_strip  # noqa: E402
import test_exif_strip  # noqa: E402
import trainer  # noqa: E402
import utility_ops  # noqa: E402

TOKEN = "u" * 16

# 補助機能の九つの op の名前（U1911）
UTILITY_NAMES = ("utility_unit", "utility_wareki", "utility_terms", "utility_redact", "utility_diff",
                 "utility_exif", "utility_timeline", "utility_geojson", "utility_stl")

# 試験用の GeoJSON（点 2・線 1・面 1、経度 138〜141、緯度 34〜37）
GEO_SAMPLE = {"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"name": "a"}, "geometry": {"type": "Point", "coordinates": [138, 34]}},
    {"type": "Feature", "properties": {"name": "b"}, "geometry": {"type": "Point", "coordinates": [141, 37]}},
    {"type": "Feature", "properties": {}, "geometry": {"type": "LineString", "coordinates": [[139, 35], [140, 36]]}},
    {"type": "Feature", "properties": {}, "geometry": {"type": "Polygon",
                                                       "coordinates": [[[138, 34], [139, 35], [140, 34], [138, 34]]]}},
]}

# 試験用の ASCII の STL（三角形 2 つ）
STL_SAMPLE = """solid sample
  facet normal 0 0 1
    outer loop
      vertex 0 0 0
      vertex 1 0 0
      vertex 0 1 0
    endloop
  endfacet
  facet normal 0 0 1
    outer loop
      vertex 0 0 0
      vertex 2 0 0
      vertex 0 3 4
    endloop
  endfacet
endsolid sample
"""


class UtilityOpsTest(unittest.TestCase):
    # {"責務":{"UtilityOpsTest":"九つの補助機能の op の正常系と、引数の誤りの拒否を確かめる"},"処理":["各 op を正しい要求で呼び、結果の形を確かめる","誤った要求で trainer.InputError になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_unit_converts_inch_to_cm(self):
        # {"責務":{"test_unit_converts_inch_to_cm":"utility_unit が 1 inch を 2.54 cm に換算することを確かめる"},"処理":["value・src・dst を渡す","value の結果を見る"],"引数":{},"戻り値":{},"副作用":{}}
        res = utility_ops.utility_unit_op({"value": 1, "src": "inch", "dst": "cm"})
        self.assertAlmostEqual(res["value"], 2.54, places=9)

    def test_unit_rejects_mismatch_and_bad_value(self):
        # {"責務":{"test_unit_rejects_mismatch_and_bad_value":"種類の違う単位と数でない value を拒否することを確かめる"},"処理":["長さと質量の換算を試す","value に文字列と真偽値を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_unit_op({"value": 1, "src": "m", "dst": "kg"})
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_unit_op({"value": "1", "src": "m", "dst": "cm"})
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_unit_op({"value": True, "src": "m", "dst": "cm"})

    def test_wareki_both_directions(self):
        # {"責務":{"test_wareki_both_directions":"西暦から和暦、和暦から西暦の両方向を確かめる"},"処理":["西暦 2026-12-14 を和暦にする","令和元年の 5 月 1 日を西暦に戻す"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(utility_ops.utility_wareki_op({"year": 2026, "month": 12, "day": 14}),
                         {"wareki": "令和8年12月14日"})
        self.assertEqual(utility_ops.utility_wareki_op({"era": "令和", "year": "元", "month": 5, "day": 1}),
                         {"year": 2019, "month": 5, "day": 1})

    def test_wareki_rejects_bad_types(self):
        # {"責務":{"test_wareki_rejects_bad_types":"和暦の引数の型違いと不正な日付を拒否することを確かめる"},"処理":["月に文字列を渡す","未知の元号を渡す","存在しない日付を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_wareki_op({"year": 2026, "month": "12", "day": 14})
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_wareki_op({"era": "江戸", "year": 1, "month": 1, "day": 1})
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_wareki_op({"year": 2026, "month": 2, "day": 30})

    def test_terms_finds_banned_word(self):
        # {"責務":{"test_terms_finds_banned_word":"禁止語の位置と推奨語を返すことを確かめる"},"処理":["本文に禁止語を一つ入れる","found の件数と推奨語を見る"],"引数":{},"戻り値":{},"副作用":{}}
        res = utility_ops.utility_terms_op({"text": "今日は見れる", "pairs": [{"ban": "見れる", "prefer": "見られる"}]})
        self.assertEqual(len(res["found"]), 1)
        self.assertEqual(res["found"][0]["start"], 3)
        self.assertEqual(res["found"][0]["prefer"], "見られる")

    def test_terms_rejects_bad_pairs(self):
        # {"責務":{"test_terms_rejects_bad_pairs":"pairs が空・text が文字列でない時の拒否を確かめる"},"処理":["空の pairs を渡す","text に数を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_terms_op({"text": "本文", "pairs": []})
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_terms_op({"text": 3, "pairs": [{"ban": "a", "prefer": "b"}]})

    def test_redact_masks_phone(self):
        # {"責務":{"test_redact_masks_phone":"電話番号が伏せ字になり、件数が 1 になることを確かめる"},"処理":["ハイフン付きの電話を含む文を渡す","伏せ字の文と件数を見る"],"引数":{},"戻り値":{},"副作用":{}}
        res = utility_ops.utility_redact_op({"text": "連絡先は03-1234-5678です。"})
        self.assertEqual(res, {"masked": "連絡先は＊です。", "count": 1})

    def test_redact_rejects_non_string(self):
        # {"責務":{"test_redact_rejects_non_string":"text が文字列でない時の拒否を確かめる"},"処理":["数を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_redact_op({"text": 12})

    def test_diff_lists_kinds(self):
        # {"責務":{"test_diff_lists_kinds":"行の差分の種類（same・add・del）を返すことを確かめる"},"処理":["一行だけ変えた二つの文書を比べる","行の種類の並びを見る"],"引数":{},"戻り値":{},"副作用":{}}
        res = utility_ops.utility_diff_op({"old": "a\nb\n", "new": "a\nc\n"})
        kinds = [line["kind"] for line in res["lines"]]
        self.assertEqual(kinds, ["same", "del", "add"])

    def test_diff_rejects_non_string(self):
        # {"責務":{"test_diff_rejects_non_string":"old・new が文字列でない時の拒否を確かめる"},"処理":["new に数を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_diff_op({"old": "a", "new": 1})

    def test_exif_removes_gps(self):
        # {"責務":{"test_exif_removes_gps":"base64 の JPEG から GPS の値が消え、長さが変わらないことを確かめる"},"処理":["GPS を含む JPEG を組み立てて base64 にする","utility_exif で位置情報を消す","部品の strip_gps の結果と同じで、入力と長さが同じ、内容が変わっていることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        src = test_exif_strip._build_jpeg(gps=True)
        res = utility_ops.utility_exif_op({"data_b64": base64.b64encode(src).decode("ascii")})
        out = base64.b64decode(res["data_b64"])
        self.assertEqual(out, exif_strip.strip_gps(src))
        self.assertEqual(len(out), len(src))
        self.assertEqual(res["size"], len(src))
        self.assertNotEqual(out, src)

    def test_exif_rejects_bad_input(self):
        # {"責務":{"test_exif_rejects_bad_input":"base64 でない・JPEG でない入力の拒否を確かめる"},"処理":["base64 として不正な文字列を渡す","JPEG でないバイト列を base64 にして渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_exif_op({"data_b64": "!!!not base64!!!"})
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_exif_op({"data_b64": base64.b64encode(b"not a jpeg").decode("ascii")})

    def test_timeline_sorts_events_stably(self):
        # {"責務":{"test_timeline_sorts_events_stably":"日付つきの出来事が昇順になり、同日は出現順を保つことを確かめる"},"処理":["同日の二件を含む events を渡す","並びを見る"],"引数":{},"戻り値":{},"副作用":{}}
        res = utility_ops.utility_timeline_op({"events": [
            {"date": "2026-12-14", "text": "b"},
            {"date": "2026-01-01", "text": "a"},
            {"date": "2026-12-14", "text": "c"},
        ]})
        self.assertEqual([e["text"] for e in res["events"]], ["a", "b", "c"])

    def test_timeline_extracts_dates_from_text(self):
        # {"責務":{"test_timeline_extracts_dates_from_text":"本文から西暦の日付を出現順に取り出し、2 月 30 日を除くことを確かめる"},"処理":["日付を三つ含む本文（一つは存在しない日付）を渡す","dates と sorted を見る"],"引数":{},"戻り値":{},"副作用":{}}
        res = utility_ops.utility_timeline_op({"text": "2026年12月14日と2026/02/30と2025/01/02"})
        self.assertEqual(res["dates"], ["2026-12-14", "2025-01-02"])
        self.assertEqual(res["sorted"], ["2025-01-02", "2026-12-14"])

    def test_timeline_rejects_bad_events(self):
        # {"責務":{"test_timeline_rejects_bad_events":"events の日付の形式違いと型違いの拒否を確かめる"},"処理":["日付が YYYY-MM-DD でない要素を渡す","events が一覧でない時を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_timeline_op({"events": [{"date": "2026/12/14", "text": "x"}]})
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_timeline_op({"events": "x"})

    def test_geojson_summary(self):
        # {"責務":{"test_geojson_summary":"GeoJSON の件数・範囲を返すことを確かめる"},"処理":["点 2・線 1・面 1 の文書を渡す","件数と範囲を見る"],"引数":{},"戻り値":{},"副作用":{}}
        res = utility_ops.utility_geojson_op({"text": json.dumps(GEO_SAMPLE)})
        self.assertEqual(res["counts"], {"LineString": 1, "Point": 2, "Polygon": 1})
        self.assertEqual(res["lon"], {"min": 138, "max": 141})

    def test_geojson_rejects_non_geojson(self):
        # {"責務":{"test_geojson_rejects_non_geojson":"JSON でない入力と型違いの拒否を確かめる"},"処理":["JSON でない文字列を渡す","text に数を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_geojson_op({"text": "{not json"})
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_geojson_op({"text": 5})

    def test_stl_summary(self):
        # {"責務":{"test_stl_summary":"ASCII の STL の三角形の数と範囲を返すことを確かめる"},"処理":["三角形 2 つの STL を渡す","三角形の数と最大の座標を見る"],"引数":{},"戻り値":{},"副作用":{}}
        res = utility_ops.utility_stl_op({"text": STL_SAMPLE})
        self.assertEqual(res["triangles"], 2)
        self.assertEqual(res["max"], {"x": 2.0, "y": 3.0, "z": 4.0})

    def test_stl_rejects_non_ascii_stl(self):
        # {"責務":{"test_stl_rejects_non_ascii_stl":"solid で始まらない入力の拒否を確かめる"},"処理":["バイナリに見える文字列を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            utility_ops.utility_stl_op({"text": "\x00\x01binary"})

    def test_unknown_op_is_not_registered(self):
        # {"責務":{"test_unknown_op_is_not_registered":"登録の表に無い op 名が無いことを確かめる"},"処理":["九つの名前が表にあることを確かめる","未知の名前が表に無いことを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(sorted(utility_ops.OPS), sorted(UTILITY_NAMES))
        self.assertNotIn("utility_nope", utility_ops.OPS)


class UtilityOpsServerTest(unittest.TestCase):
    # {"責務":{"UtilityOpsServerTest":"学習の要求の入口で九つの op の許可・未知の名前の 404・型違いの 400 を確かめる"},"処理":["N-gram のパッケージを一時に作り、ループバックのサーバーを起こす"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"N-gram のパッケージを作り、ループバックのサーバーを起こす"},"処理":["データと成果物を一時フォルダに作る","パッケージを作り build_server で起こす"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダ"}}
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        cls.pkg = os.path.join(cls.tmp.name, "pkg")
        os.makedirs(cls.pkg)
        package.package_build({"out_dir": cls.pkg, "roles": {"conversation": model}})
        cls.srv = serve_main.build_server("package", cls.pkg, "127.0.0.1", 0, token=TOKEN)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"サーバーを止め、一時フォルダを消す"},"処理":["shutdown と server_close を呼ぶ","一時フォルダを消す"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを消す"}}
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # {"責務":{"post":"/ops/<名前> へ JSON を送り、状態と応答の辞書を返す"},"引数":{"name":"op の名前","req":"要求の辞書"},"戻り値":"(状態, 辞書)","副作用":{"通信":"ループバックへ送る"}}
    def post(self, name, req):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request("POST", "/ops/" + name, body=json.dumps(req).encode("utf-8"),
                         headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8"))
        finally:
            conn.close()

    def test_all_nine_are_allowed(self):
        # {"責務":{"test_all_nine_are_allowed":"九つの名前が学習の要求の許可リストに入っていることを確かめる"},"処理":["LEARN_OPS に九つの名前があるかを見る"],"引数":{},"戻り値":"なし","副作用":{}}
        for name in UTILITY_NAMES:
            self.assertIn(name, serve_main.LEARN_OPS, name)

    def test_unknown_name_is_404(self):
        # {"責務":{"test_unknown_name_is_404":"未知の補助機能の名前が 404 で拒否されることを確かめる"},"処理":["utility_nope を POST し、404 を見る"],"引数":{},"戻り値":"なし","副作用":{}}
        status, doc = self.post("utility_nope", {})
        self.assertEqual(status, 404)
        self.assertIn("許可されていない", doc["error"])

    def test_normal_call_returns_result(self):
        # {"責務":{"test_normal_call_returns_result":"許可された op を呼ぶと result の辞書が返ることを確かめる"},"処理":["utility_wareki を POST し、200 と result を見る"],"引数":{},"戻り値":"なし","副作用":{}}
        status, doc = self.post("utility_wareki", {"year": 2026, "month": 12, "day": 14})
        self.assertEqual(status, 200)
        self.assertEqual(doc["result"], {"wareki": "令和8年12月14日"})

    def test_type_error_is_400_with_error(self):
        # {"責務":{"test_type_error_is_400_with_error":"引数の型違いが 400 と error の辞書で返ることを確かめる"},"処理":["utility_unit に文字列の value を POST し、400 と error を見る"],"引数":{},"戻り値":"なし","副作用":{}}
        status, doc = self.post("utility_unit", {"value": "1", "src": "m", "dst": "cm"})
        self.assertEqual(status, 400)
        self.assertIn("value", doc["error"])


if __name__ == "__main__":
    unittest.main()
