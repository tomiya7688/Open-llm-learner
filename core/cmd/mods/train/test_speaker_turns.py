# speaker_turns.merge_speaker_turns の試験（U2801）。
# {"責務":{"SpeakerTurnsTest":"同じ話者の結合、交互の話者、空の列、各拒否条件を確かめる"},
#  "処理":["正常系の区間の内容と終了秒を比べる","各拒否条件で ValueError が出るか確かめる"],
#  "引数":{},"戻り値":{},"副作用":{},"エラー":{}}

import unittest

from speaker_turns import merge_speaker_turns


def _u(speaker="A", start=0.0, text="本文"):
    # 試験用の発言 dict を作る
    return {"speaker": speaker, "start": start, "text": text}


# {"責務":{"SpeakerTurnsTest":"merge_speaker_turns の仕様どおりの動きを試験する"},
#  "処理":["結合・交互・空の列を確かめる","拒否条件を一つずつ確かめる"],
#  "引数":{},"戻り値":{},"副作用":{},"エラー":{}}
class SpeakerTurnsTest(unittest.TestCase):
    # 空の列は空の列を返す
    def test_empty_input_returns_empty_list(self):
        self.assertEqual(merge_speaker_turns([]), [])

    # 同じ話者が続く発言は一つの区間にまとめ、本文を改行で連結する
    def test_consecutive_same_speaker_is_merged(self):
        utterances = [
            _u("A", 0.0, "こんにちは"),
            _u("A", 1.5, "今日は"),
            _u("A", 3.0, "よろしく"),
        ]
        self.assertEqual(merge_speaker_turns(utterances), [
            {"speaker": "A", "start": 0.0, "end": 3.0, "text": "こんにちは\n今日は\nよろしく"},
        ])

    # 話者が交互に変わる場合は、発言ごとに区間を作り、終了は次の開始になる
    def test_alternating_speakers_make_separate_turns(self):
        utterances = [
            _u("A", 0.0, "一"),
            _u("B", 2.0, "二"),
            _u("A", 4.0, "三"),
            _u("B", 7.0, "四"),
        ]
        self.assertEqual(merge_speaker_turns(utterances), [
            {"speaker": "A", "start": 0.0, "end": 2.0, "text": "一"},
            {"speaker": "B", "start": 2.0, "end": 4.0, "text": "二"},
            {"speaker": "A", "start": 4.0, "end": 7.0, "text": "三"},
            {"speaker": "B", "start": 7.0, "end": 7.0, "text": "四"},
        ])

    # 同じ話者が途中に挟まる場合も、連続する部分だけをまとめる
    def test_same_speaker_after_change_is_merged_only_when_consecutive(self):
        utterances = [
            _u("A", 0, "a1"),
            _u("A", 1, "a2"),
            _u("B", 2, "b1"),
            _u("B", 3, "b2"),
            _u("A", 4, "a3"),
        ]
        result = merge_speaker_turns(utterances)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["text"], "a1\na2")
        self.assertEqual(result[1]["text"], "b1\nb2")
        self.assertEqual(result[2], {"speaker": "A", "start": 4, "end": 4, "text": "a3"})

    # 同じ秒の発言は昇順として許可される
    def test_equal_start_seconds_are_allowed(self):
        result = merge_speaker_turns([_u("A", 1.0, "x"), _u("B", 1.0, "y")])
        self.assertEqual(result[0]["end"], 1.0)
        self.assertEqual(result[1]["end"], 1.0)

    # 整数の秒も受け付け、出力の開始秒は入力の値のまま返す
    def test_integer_seconds_are_accepted(self):
        result = merge_speaker_turns([_u("A", 0, "x"), _u("B", 5, "y")])
        self.assertEqual(result[0]["start"], 0)
        self.assertEqual(result[0]["end"], 5)

    # 話者が空の文字列なら拒否する
    def test_empty_speaker_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("", 0)])

    # 話者が空白だけの場合も空として拒否する
    def test_blank_speaker_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("   ", 0)])

    # 話者が文字列でなければ拒否する
    def test_non_string_speaker_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([{"speaker": 1, "start": 0, "text": "x"}])

    # 開始秒が負なら拒否する
    def test_negative_start_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("A", -0.1)])

    # 開始秒が NaN なら拒否する
    def test_nan_start_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("A", float("nan"))])

    # 開始秒が正の無限大なら拒否する
    def test_positive_infinity_start_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("A", float("inf"))])

    # 開始秒が負の無限大なら拒否する
    def test_negative_infinity_start_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("A", float("-inf"))])

    # bool は数として扱わず、開始秒に使えば拒否する
    def test_bool_start_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("A", True)])
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("A", False)])

    # 開始秒が文字列なら拒否する
    def test_string_start_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([{"speaker": "A", "start": "1", "text": "x"}])

    # 開始秒が昇順でなければ拒否する
    def test_unsorted_start_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("A", 2.0), _u("B", 1.0)])

    # 発言が dict でなければ拒否する
    def test_non_dict_utterance_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns(["A"])
        with self.assertRaises(ValueError):
            merge_speaker_turns([None])

    # 本文が文字列でなければ拒否する
    def test_non_string_text_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([{"speaker": "A", "start": 0, "text": None}])

    # {"責務":{"test_single_utterance_end_equals_start":"発言が1件のとき、終了は開始と同じ秒になることを確かめる"}}
    def test_single_utterance_end_equals_start(self):
        self.assertEqual(merge_speaker_turns([_u("A", 2.5, "x")]), [
            {"speaker": "A", "start": 2.5, "end": 2.5, "text": "x"},
        ])

    # {"責務":{"test_empty_text_is_kept_as_line":"空の本文も改行の区切りとして残ることを確かめる"}}
    def test_empty_text_is_kept_as_line(self):
        result = merge_speaker_turns([_u("A", 0, ""), _u("A", 1, "b")])
        self.assertEqual(result[0]["text"], "\nb")

    # {"責務":{"test_zero_length_turns_on_equal_start":"同じ秒で話者が変わると、長さ0の区間が並ぶことを確かめる"}}
    def test_zero_length_turns_on_equal_start(self):
        result = merge_speaker_turns([_u("A", 1, "x"), _u("B", 1, "y"), _u("A", 1, "z")])
        self.assertEqual([(t["start"], t["end"]) for t in result], [(1, 1), (1, 1), (1, 1)])

    # {"責務":{"test_long_same_speaker_run_joins_all_lines":"500件の同じ話者の発言が一区間に全て連結されることを確かめる"}}
    def test_long_same_speaker_run_joins_all_lines(self):
        utterances = [_u("A", i, f"t{i}") for i in range(500)]
        result = merge_speaker_turns(utterances)
        self.assertEqual(len(result), 1)
        lines = result[0]["text"].split("\n")
        self.assertEqual(len(lines), 500)
        self.assertEqual((lines[0], lines[-1]), ("t0", "t499"))
        self.assertEqual(result[0]["end"], 499)

    # {"責務":{"test_speaker_names_are_not_trimmed":"前後に空白のある話者名は別の話者として扱うことを確かめる"}}
    def test_speaker_names_are_not_trimmed(self):
        result = merge_speaker_turns([_u(" A", 0, "x"), _u("A", 1, "y")])
        self.assertEqual([t["speaker"] for t in result], [" A", "A"])

    # {"責務":{"test_large_finite_start_is_accepted":"大きい有限の秒も受け付け、そのまま返すことを確かめる"}}
    def test_large_finite_start_is_accepted(self):
        result = merge_speaker_turns([_u("A", 1e300, "x")])
        self.assertEqual((result[0]["start"], result[0]["end"]), (1e300, 1e300))

    # {"責務":{"test_error_message_points_to_bad_index":"拒否時のエラー文に、問題のある発言の位置が出ることを確かめる"}}
    def test_error_message_points_to_bad_index(self):
        utterances = [_u("A", 0), _u("B", 1), {"speaker": "", "start": 2, "text": "x"}]
        with self.assertRaisesRegex(ValueError, "発言 2 "):
            merge_speaker_turns(utterances)

    # {"責務":{"test_input_is_not_mutated":"入力の発言 dict が並べ替えや結合で変わらないことを確かめる"}}
    def test_input_is_not_mutated(self):
        utterances = [_u("A", 0, "a"), _u("A", 1, "b"), _u("B", 2, "c")]
        snapshot = [dict(u) for u in utterances]
        merge_speaker_turns(utterances)
        self.assertEqual(utterances, snapshot)

    # {"責務":{"test_tuple_input_is_accepted":"発言の列としてタプルを渡しても動くことを確かめる"}}
    def test_tuple_input_is_accepted(self):
        result = merge_speaker_turns((_u("A", 0, "x"), _u("B", 1, "y")))
        self.assertEqual(len(result), 2)

    # {"責務":{"test_string_input_is_rejected":"文字列を発言の列として渡すと拒否することを確かめる"}}
    def test_string_input_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns("ab")

    # {"責務":{"test_missing_key_is_rejected":"speaker または text のキーが無いと拒否することを確かめる"}}
    def test_missing_key_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([{"speaker": "A", "start": 0}])
        with self.assertRaises(ValueError):
            merge_speaker_turns([{"start": 0, "text": "x"}])

    # {"責務":{"test_unsorted_within_same_speaker_is_rejected":"同じ話者の中でも開始秒が戻ると拒否することを確かめる"}}
    def test_unsorted_within_same_speaker_is_rejected(self):
        with self.assertRaises(ValueError):
            merge_speaker_turns([_u("A", 3), _u("A", 3), _u("A", 2)])


if __name__ == "__main__":
    unittest.main()
