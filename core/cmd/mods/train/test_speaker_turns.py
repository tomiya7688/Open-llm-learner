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


if __name__ == "__main__":
    unittest.main()
