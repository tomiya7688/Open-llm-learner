# 補助機能の第八陣の op（U3301・U3304・U3305）の試験。各 op の正常系、型違いで trainer.InputError になること、資源の区分の写し方、許可リストと登録の両方に名前があることを確かめる。
# {"責務":{"test_assist_ops2":"16 個の op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["各 op を正しい要求で呼び、結果の形と中身を確かめる","型違いの要求で trainer.InputError になることを確かめる","資源の区分の写し方と、LEARN_OPS と OPS の名前の一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops2  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# 正常系の入力と、期待する結果の形（op の名前 → (要求, 結果の判定用の値)）
NORMAL = {
    "utility_shopping": {"recipes": [[{"name": "卵", "amount": 2, "unit": "個"}], [{"name": "卵", "amount": 1, "unit": "個"}]]},
    "utility_flashcards_parse": {"text": "表,裏,メモ\nhello,こんにちは,\n"},
    "utility_flashcards_write": {"cards": [{"front": "a", "back": "b"}]},
    "utility_deadline": {"today": "2026-12-14", "deadline": "2026-12-18", "holidays": []},
    "utility_toc": {"markdown": "# A\n## B b\n"},
    "utility_readability": {"text": "今日は晴れです。明日は雨です。"},
    "utility_table_check": {"markdown": "|a|b|\n|-|-|\n|1|2|3|\n"},
    "utility_chunks": {"text": "一文目です。二文目です。三文目です。", "max_chars": 8, "overlap": 2},
    "utility_jsonl": {"text": '{"q": "a"}\n{"x": 1}\n', "required_keys": ["q"], "max_chars": 10},
    "utility_model_card": {"config": {"name": "m1"}, "metrics": {"acc": 0.9}},
    "utility_loss_trend": {"losses": [5, 4, 3, 2, 1, 1], "window": 2, "flat_ratio": 0.01},
    "utility_spaced": {"prev_interval": 0, "correct": True, "streak": 0},
    "utility_preset": {"use": "文章の要約", "ram_gb": 64, "vram_gb": 24},
    "utility_biblio_search": {"text": "@article{k1, title={Deep Learning}, author={A}, year={2020}}", "query": "deep", "field": "title"},
    "utility_biblio_format": {"item": {"title": "題名", "authors": ["山田"], "year": 2020, "venue": "誌"}},
    "utility_code_check": {"text": "4006381333931"},
    "utility_barcode": {"bits": [1,0,1,0,0,0,1,1,0,1,0,1,0,0,1,1,1,0,1,0,1,1,1,1,0,1,1,1,1,0,1,0,0,0,1,0,0,1,0,1,1,0,0,1,1,0,1,0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1,0,1,1,0,0,1,1,0,1,0,1]},
    "utility_transpose": {"text": "CDEF", "semitones": 2},
    "utility_captions": {"sentences": ["ab", "cdef"], "total_seconds": 6, "max_chars": 10},
    "utility_musicxml_read": {"xml_text": "<score-partwise><part id=\"P1\"><measure><note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration></note></measure></part></score-partwise>"},
    "utility_crossref_query": {"title": "Deep Learning", "author": "Smith", "rows": 5},
    "utility_barcode_scan": {"gray": [[255] * 120]},
    "utility_moe_gguf_plan": {"plan": {"n_layer": 1, "expert_count": 2, "tensors": []}},
    "utility_interp_pipeline": {"stages": ["asr", "mt"], "segments": ["a", "b"]},
    "utility_choreo_steps": {"text": "1 2 3 4 ターン"},
    "utility_musicxml_to_abc": {"notes": [{"step": "C", "alter": 0, "octave": 4, "duration": 1, "rest": False}]},
    "utility_crossref_to_bibtex": {"item": {"title": "Deep", "authors": ["Smith, J"], "year": 2020}},
}

# 型違いの要求（op の名前 → 誤った要求）。どれも trainer.InputError になる
BAD = {
    "utility_shopping": {"recipes": "卵"},
    "utility_flashcards_parse": {"text": 1},
    "utility_flashcards_write": {"cards": None},
    "utility_deadline": {"today": "2026-12-14", "deadline": "2026-12-18", "holidays": "x"},
    "utility_toc": {"markdown": None},
    "utility_readability": {"text": ["x"]},
    "utility_table_check": {"markdown": 3},
    "utility_chunks": {"text": "a", "max_chars": True, "overlap": 0},
    "utility_jsonl": {"text": "{}", "required_keys": [1], "max_chars": 10},
    "utility_model_card": {"config": "name", "metrics": {}},
    "utility_loss_trend": {"losses": [1, 2], "window": 1.5, "flat_ratio": 0.1},
    "utility_spaced": {"prev_interval": 0, "correct": 1, "streak": 0},
    "utility_preset": {"use": "文章", "ram_gb": "16", "vram_gb": 8},
    "utility_biblio_search": {"text": "x", "query": "", "field": "title"},
    "utility_biblio_format": {"item": ["題名"]},
    "utility_code_check": {"text": 4006381333931},
    "utility_barcode": {"bits": "101"},
    "utility_transpose": {"text": "CDEF", "semitones": 2.0},
    "utility_captions": {"sentences": ["ab", 3], "total_seconds": 6, "max_chars": 10},
}


class AssistOps2Test(unittest.TestCase):
    # {"責務":{"AssistOps2Test":"16 個の op の正常系と、型違いの拒否を確かめる"},"処理":["正常系を各 op に一件ずつ呼ぶ","型違いの要求で InputError になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_every_op_normal_case(self):
        # {"責務":{"test_every_op_normal_case":"各 op の正常系の結果の中身を確かめる"},"処理":["各 op を正常系の要求で呼ぶ","結果の値を期待する値と比べる"],"引数":{},"戻り値":{},"副作用":{}}
        expect = {
            "utility_shopping": {"items": [{"name": "卵", "amount": 3, "unit": "個"}]},
            "utility_flashcards_write": {"csv_text": "表,裏,メモ\na,b,\n"},
            "utility_deadline": {"counts": {"calendar_days": 4, "business_days": 4}},
            "utility_table_check": {"problems": [{"line": 3, "expected": 2, "actual": 3}]},
            "utility_chunks": {"chunks": ["一文目です。", "す。二文目です。", "す。三文目です。"]},
            "utility_jsonl": {"ok_lines": 1, "problems": [{"line": 2, "reason": "必須キーがない: q"}]},
            "utility_spaced": {"interval_days": 1, "streak": 1},
            "utility_biblio_format": {"reference": "山田（2020）．題名．誌．"},
            "utility_code_check": {"digits": "4006381333931", "kind": "EAN-13", "valid": True},
            "utility_barcode": {"ok": True, "code": "4006381333931"},
            "utility_captions": {"captions": [
                {"start": 0.0, "end": 2.0, "text": "ab"},
                {"start": 2.0, "end": 6.0, "text": "cdef"},
            ]},
        }
        for name, req in NORMAL.items():
            with self.subTest(op=name):
                res = assist_ops2.OPS[name](req)
                self.assertIsInstance(res, dict)
                if name in expect:
                    self.assertEqual(res, expect[name])

    def test_toc_and_loss_trend_shapes(self):
        # {"責務":{"test_toc_and_loss_trend_shapes":"組の戻り値を項目に分けた目次と、損失の判定の中身を確かめる"},"処理":["目次の entries と toc を見る","損失の判定が下がっているかを見る"],"引数":{},"戻り値":{},"副作用":{}}
        toc = assist_ops2.utility_toc_op(NORMAL["utility_toc"])
        self.assertEqual(toc["entries"], [{"level": 1, "title": "A", "anchor": "a"}, {"level": 2, "title": "B b", "anchor": "b-b"}])
        self.assertIn("[A](#a)", toc["toc"])
        trend = assist_ops2.utility_loss_trend_op(NORMAL["utility_loss_trend"])
        self.assertEqual(trend["verdict"], "下がっている")

    def test_bad_types_raise_input_error(self):
        # {"責務":{"test_bad_types_raise_input_error":"型違いの要求が trainer.InputError になることを確かめる"},"処理":["op ごとに誤った要求を渡す","InputError が出ることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        for name, req in BAD.items():
            with self.subTest(op=name):
                with self.assertRaises(trainer.InputError):
                    assist_ops2.OPS[name](req)

    def test_valueerror_from_part_becomes_input_error(self):
        # {"責務":{"test_valueerror_from_part_becomes_input_error":"部品の ValueError（日付の形の誤り）が InputError に変わることを確かめる"},"処理":["誤った日付で締め切りを数える","InputError になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            assist_ops2.utility_deadline_op({"today": "2026-13-01", "deadline": "2026-12-18", "holidays": []})

    def test_preset_resource_level(self):
        # {"責務":{"test_preset_resource_level":"RAM と VRAM の低い方の区分で資源の区分が決まることを確かめる"},"処理":["区分の境目の値を渡し、低い方の区分が使われるかを見る"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(assist_ops2._resource_level(8, 4), "小")
        self.assertEqual(assist_ops2._resource_level(64, 8), "中")
        self.assertEqual(assist_ops2._resource_level(32, 16), "大")
        self.assertEqual(assist_ops2._resource_level(64, 0), "小")

    def test_preset_rejects_negative_and_nan(self):
        # {"責務":{"test_preset_rejects_negative_and_nan":"負の数と有限でない数の資源が拒否されることを確かめる"},"処理":["負の RAM を渡す","NaN の VRAM を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            assist_ops2.utility_preset_op({"use": "要約", "ram_gb": -1, "vram_gb": 8})
        with self.assertRaises(trainer.InputError):
            assist_ops2.utility_preset_op({"use": "要約", "ram_gb": 8, "vram_gb": float("nan")})

    def test_registered_in_learn_ops_and_ops(self):
        # {"責務":{"test_registered_in_learn_ops_and_ops":"16 個の名前が学習の許可リストに入り、登録の辞書にもあることを確かめる"},"処理":["LEARN_OPS と assist_ops2.OPS の名前を比べる"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(set(assist_ops2.OPS), set(NORMAL))
        new_names = {"utility_barcode", "utility_transpose", "utility_captions"}  # serve_main 未変更のため、許可リストの確認は下の別の試験で扱う
        for name in set(assist_ops2.OPS) - new_names:
            self.assertIn(name, serve_main.LEARN_OPS)
        self.assertEqual(len(assist_ops2.OPS), 27)  # 第十陣の八つ（U3513）を足した数

    def test_new_ops_registered_in_learn_ops(self):
        # {"責務":{"test_new_ops_registered_in_learn_ops":"utility_barcode・utility_transpose・utility_captions が学習の許可リストに入ることを確かめる（serve_main 変更後に有効化する）"},"処理":["三つの名前が LEARN_OPS にあるかを見る"],"引数":{},"戻り値":{},"副作用":{}}
        for name in ("utility_barcode", "utility_transpose", "utility_captions"):
            self.assertIn(name, serve_main.LEARN_OPS)

    def test_tenth_batch_registered_in_ops_and_learn_ops(self):
        # {"責務":{"test_tenth_batch_registered_in_ops_and_learn_ops":"第十陣の八つの名前が登録（OPS）と学習の許可リスト（LEARN_OPS）の両方にあることを確かめる"},"処理":["八つの名前を順に、OPS と LEARN_OPS にあるかを見る"],"引数":{},"戻り値":{},"副作用":{}}
        tenth = (
            "utility_musicxml_read", "utility_crossref_query", "utility_barcode_scan", "utility_moe_gguf_plan",
            "utility_interp_pipeline", "utility_choreo_steps", "utility_musicxml_to_abc", "utility_crossref_to_bibtex",
        )
        for name in tenth:
            with self.subTest(op=name):
                self.assertIn(name, assist_ops2.OPS)
                self.assertIn(name, serve_main.LEARN_OPS)

    def test_tenth_batch_normal_results(self):
        # {"責務":{"test_tenth_batch_normal_results":"第十陣の正常な入力で、部品の関数と同じ結果の形が返ることを確かめる"},"処理":["MusicXML を読み、ABC と BibTeX に変換する","検索の問い合わせと読み取り・計画・通訳・振付を正常な入力で呼ぶ","バーコードの一行を読み、95 要素の 0/1 から EAN-13 を得る"],"引数":{},"戻り値":{},"副作用":{}}
        xml = "<score-partwise><part id=\"P1\"><measure><note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration></note><note><rest/><duration>1</duration></note></measure></part></score-partwise>"
        notes = assist_ops2.utility_musicxml_read_op({"xml_text": xml})["notes"]
        self.assertEqual(len(notes), 2)
        self.assertEqual(assist_ops2.utility_musicxml_to_abc_op({"notes": notes}), {"abc": "Cz"})
        self.assertEqual(
            assist_ops2.utility_crossref_query_op({"title": "Deep Learning", "author": "Smith", "rows": 5}),
            {"query": "query.bibliographic=Deep+Learning&query.author=Smith&rows=5"},
        )
        pipe = assist_ops2.utility_interp_pipeline_op({"stages": ["asr", "mt"], "segments": ["a", "b"]})
        self.assertEqual(pipe["results"], ["a", "b"])
        self.assertEqual(pipe["errors"], [])
        self.assertEqual([s["count"] for s in pipe["stats"]], [2, 2])
        steps = assist_ops2.utility_choreo_steps_op({"text": "1 2 3 4 ターン"})
        self.assertEqual((steps["beats"], steps["steps"]), (10, ["ターン"]))
        bib = assist_ops2.utility_crossref_to_bibtex_op({"item": {"title": "Deep", "authors": ["Smith, J"], "year": 2020}})
        self.assertTrue(bib["bibtex"].startswith("@article{Smith2020,"))
        plan = assist_ops2.utility_moe_gguf_plan_op({"plan": {"n_layer": 1, "expert_count": 2, "tensors": []}})
        self.assertTrue(plan["problems"])  # 名前の欠けは一覧で返る
        # 一行ぶんの 0/1 の列を、黒（1）の画素が 0 の輝度にして読む。EAN-13 の 4006381333931 が読める
        bits = [1,0,1,0,0,0,1,1,0,1,0,1,0,0,1,1,1,0,1,0,1,1,1,1,0,1,1,1,1,0,1,0,0,0,1,0,0,1,0,1,1,0,0,1,1,0,1,0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1,0,1,1,0,0,1,1,0,1,0,1]
        gray = [[0 if b else 255 for b in bits]]
        scan = assist_ops2.utility_barcode_scan_op({"gray": gray})
        self.assertTrue(scan["ok"])
        self.assertEqual(scan["code"], "4006381333931")


if __name__ == "__main__":
    unittest.main()
