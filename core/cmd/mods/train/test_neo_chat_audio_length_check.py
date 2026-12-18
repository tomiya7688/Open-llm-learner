# neo_chat_audio_length_check（U9236）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"音声の長さの範囲確認と、型違いの拒否を試験する"}}
import unittest

from neo_chat_audio_length_check import neo_chat_audio_length_check


class NeoChatAudioLengthCheckTest(unittest.TestCase):
    # {"責務":{"NeoChatAudioLengthCheckTest":"音声の長さの判定結果と拒否する入力を試験する"}}

    # 試験名: 範囲内（0 より大きく 600 以下）は ok になる
    def test_in_range_is_ok(self):
        self.assertEqual(neo_chat_audio_length_check(0.5), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_audio_length_check(600), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_audio_length_check(12), {"ok": True, "problems": []})

    # 試験名: 0 と 600 を超える値は problems に入る
    def test_out_of_range_adds_problem(self):
        for length in (0, 0.0, -1.5, 600.01, 3600):
            with self.subTest(length=length):
                result = neo_chat_audio_length_check(length)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 試験名: NaN は範囲外として problems に入る
    def test_nan_is_out_of_range(self):
        result = neo_chat_audio_length_check(float("nan"))
        self.assertFalse(result["ok"])

    # 試験名: bool・文字列などの型違いは TypeError
    def test_wrong_type_raises_type_error(self):
        for value in (True, "10", None, [10]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_chat_audio_length_check(value)


if __name__ == "__main__":
    unittest.main()
