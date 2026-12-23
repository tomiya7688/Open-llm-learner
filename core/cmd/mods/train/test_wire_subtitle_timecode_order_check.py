# wire_subtitle_timecode_order_check の試験（unittest）。順序の正しい cue、重なり、start >= end、形式の不正、空の一覧、必須キー欠落、型違い（cues・bool・str）、params の型違い、省略、OP_NAME、params の不変を確かめる。
# {"責務":{"module":"wire_subtitle_timecode_order_check.run と OP_NAME、および neo 側の判定を標準ライブラリの unittest で確かめる"},
#  "処理":["順序の正しい cue が ok になることを確かめる","重なり・start >= end・形式不正を問題として返すことを確かめる","空の一覧が ok になることを確かめる","必須キー・型違いが ValueError になることを確かめる","params が dict でない時に TypeError になることを確かめる","params を省略した時の挙動を確かめる","params が変更されないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_subtitle_timecode_order_check as wire


# {"責務":"字幕 cue の dict を作る（試験の入力を短く書くため）","処理":["start と end を持つ dict を作る"],"引数":{"start":"開始時刻の文字列（HH:MM:SS,mmm）","end":"終了時刻の文字列（HH:MM:SS,mmm）"},"戻り値":{"型":"dict","内容":"start と end を持つ dict"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"なし"}}
def _cue(start: str, end: str) -> dict:
    # start と end を持つ dict を返す
    return {"start": start, "end": end}


class TestWireSubtitleTimecodeOrderCheck(unittest.TestCase):
    # {"責務":"run の正常系・異常系・OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 順番どおりで重ならない cue は ok が True になる
    def test_ordered_cues_are_ok(self):
        result = wire.run({"cues": [_cue("00:00:01,000", "00:00:02,000"), _cue("00:00:03,000", "00:00:04,000")]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 前の cue の終了より前に始まる cue は重なりとして問題になる
    def test_overlap_is_reported(self):
        result = wire.run({"cues": [_cue("00:00:01,000", "00:00:05,000"), _cue("00:00:04,000", "00:00:06,000")]})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("cue 1", result["problems"][0])

    # 範囲外: start が end 以上の cue は問題になる
    def test_start_not_before_end_is_reported(self):
        result = wire.run({"cues": [_cue("00:00:05,000", "00:00:02,000")]})
        self.assertFalse(result["ok"])
        self.assertIn("cue 0", result["problems"][0])

    # 境界: start と end が同じ時刻でも start >= end として問題になる
    def test_start_equal_end_is_reported(self):
        result = wire.run({"cues": [_cue("00:00:02,000", "00:00:02,000")]})
        self.assertFalse(result["ok"])

    # 境界: 前の cue の終了と次の cue の開始が同じ時刻なら、重なりではないので ok になる
    def test_touching_cues_are_ok(self):
        result = wire.run({"cues": [_cue("00:00:01,000", "00:00:02,000"), _cue("00:00:02,000", "00:00:03,000")]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 異常系: 形式が不正な時刻は例外にならず、問題として返る
    def test_malformed_timecode_is_problem_not_exception(self):
        for bad in ("1:00:00,000", "00:00:01.000", "00:60:00,000", "00:00:01,00", "00:00:01,000\n", "ab:cd:ef,ghi"):
            with self.subTest(bad=bad):
                result = wire.run({"cues": [_cue(bad, "00:00:09,000")]})
                self.assertFalse(result["ok"])
                self.assertTrue(any("形式が不正" in p for p in result["problems"]))

    # 境界: 空の一覧は問題が無いので ok が True になる
    def test_empty_list_is_ok(self):
        self.assertEqual(wire.run({"cues": []}), {"ok": True, "problems": []})

    # 異常系: cue が dict でない時は問題として返る
    def test_non_dict_cue_is_problem(self):
        result = wire.run({"cues": ["00:00:01,000"]})
        self.assertFalse(result["ok"])
        self.assertIn("cue 0", result["problems"][0])

    # 異常系: start や end が文字列でない時は問題として返る（bool も含む）
    def test_non_str_timecode_is_problem(self):
        for bad in (True, 1, None):
            with self.subTest(bad=bad):
                result = wire.run({"cues": [{"start": bad, "end": "00:00:02,000"}]})
                self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、cues が無いので ValueError になる
    def test_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（cues）が無い時は ValueError にする
    def test_missing_cues_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": []})

    # 型違い: cues が list でない時（str・dict・None）は ValueError にする
    def test_non_list_cues_raises_value_error(self):
        for bad in ("00:00:01,000", {"start": "a", "end": "b"}, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"cues": bad})

    # 型違い: cues に bool を渡した時は ValueError にする
    def test_bool_cues_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cues": True})

    # 型違い: cues に str を渡した時は ValueError にする（一覧として扱わない）
    def test_str_cues_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"cues": "abc"})

    # 型違い: params が dict でない時（list・None・str）は TypeError にする
    def test_non_dict_params_raises_type_error(self):
        for bad in ([], None, "cues", 1):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 不変: run は params を変更しない
    def test_params_are_not_mutated(self):
        params = {"cues": [_cue("00:00:05,000", "00:00:02,000")]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 正常系: neo 側の dict が、そのまま返る（result に包まれない）
    def test_result_is_returned_as_is(self):
        result = wire.run({"cues": []})
        self.assertNotIn("result", result)
        self.assertEqual(set(result.keys()), {"ok", "problems"})

    # 範囲外: 問題の説明は cue の番号付きの文字列の一覧になる
    def test_problems_are_list_of_str_with_index(self):
        result = wire.run({"cues": [_cue("00:00:01,000", "00:00:02,000"), _cue("00:00:09,000", "00:00:03,000")]})
        self.assertIsInstance(result["problems"], list)
        self.assertTrue(all(isinstance(p, str) for p in result["problems"]))
        self.assertIn("cue 1", result["problems"][0])

    # OP_NAME: 操作の名前が規定の値になっている
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_subtitle_timecode_order_check_op")


if __name__ == "__main__":
    unittest.main()
