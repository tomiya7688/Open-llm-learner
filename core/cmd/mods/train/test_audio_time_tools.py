# audio_time_tools（U2405）の試験。正常系・逆換算の往復・区切りの端数・不正入力を確かめる。
# 実行: cd core/cmd/mods/train && python3 -m unittest test_audio_time_tools -q
# {"責務":{"module":"PCM 換算と区切り計算の unittest"},
#  "処理":["正常系（44100Hz・2ch・16bit で 1 秒 = 176400 バイト）","逆換算の往復","区切りの端数","不正入力の ValueError"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

from audio_time_tools import (
    duration_s,
    pcm_bytes,
    seconds_from_bytes,
    split_points,
)


# {"責務":{"TestDuration":"標本数から秒を求める関数の試験"},
#  "処理":["正常系の換算を確かめる","不正な標本数・レートを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
class TestDuration(unittest.TestCase):
    # {"責務":{"test_basic":"44100 標本・44100Hz が 1 秒になる"},
    #  "処理":["duration_s を呼ぶ","結果が 1.0 に近いことを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_basic(self):
        self.assertAlmostEqual(duration_s(44100, 44100), 1.0)

    # {"責務":{"test_half_second":"22050 標本・44100Hz が 0.5 秒になる"},
    #  "処理":["duration_s を呼ぶ","結果が 0.5 に近いことを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_half_second(self):
        self.assertAlmostEqual(duration_s(22050, 44100), 0.5)

    # {"責務":{"test_invalid":"標本数・サンプルレートが 1 未満や整数でない場合を拒否する"},
    #  "処理":["0・負・小数・bool・文字列を渡す","ValueError になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_invalid(self):
        for bad in (0, -1, 1.5, True, "44100"):
            with self.assertRaises(ValueError):
                duration_s(bad, 44100)
            with self.assertRaises(ValueError):
                duration_s(44100, bad)


# {"責務":{"TestPcmBytes":"秒からバイト数を求める関数の試験"},
#  "処理":["正常系の換算を確かめる","bits と引数の不正を確かめる","端数の丸めを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
class TestPcmBytes(unittest.TestCase):
    # {"責務":{"test_one_second_cd":"44100Hz・2ch・16bit の 1 秒が 176400 バイトになる"},
    #  "処理":["pcm_bytes を呼ぶ","176400 と一致することを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_one_second_cd(self):
        self.assertEqual(pcm_bytes(1, 44100, 2, 16), 176400)

    # {"責務":{"test_all_bits":"8・16・24・32 ビットでフレーム幅に応じたバイト数になる"},
    #  "処理":["1 秒・8000Hz・1ch で各ビットを換算する","1 標本あたりのバイト数の倍数になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_all_bits(self):
        self.assertEqual(pcm_bytes(1, 8000, 1, 8), 8000)
        self.assertEqual(pcm_bytes(1, 8000, 1, 16), 16000)
        self.assertEqual(pcm_bytes(1, 8000, 1, 24), 24000)
        self.assertEqual(pcm_bytes(1, 8000, 1, 32), 32000)

    # {"責務":{"test_zero":"0 秒は 0 バイトになる"},
    #  "処理":["0 秒で換算する","0 になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_zero(self):
        self.assertEqual(pcm_bytes(0, 44100, 2, 16), 0)

    # {"責務":{"test_rounding":"標本の端数は最も近い標本に丸められ、フレーム単位になる"},
    #  "処理":["0.0000125 秒（44100Hz で約 0.55 標本）を換算する","1 標本分（4 バイト）になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_rounding(self):
        self.assertEqual(pcm_bytes(0.0000125, 44100, 2, 16), 4)

    # {"責務":{"test_invalid":"不正な引数を ValueError で拒否する"},
    #  "処理":["負の秒・bool・不正な bits・チャンネル 0 を渡す","ValueError になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_invalid(self):
        with self.assertRaises(ValueError):
            pcm_bytes(-1, 44100, 2, 16)
        with self.assertRaises(ValueError):
            pcm_bytes(True, 44100, 2, 16)
        with self.assertRaises(ValueError):
            pcm_bytes(1, 44100, 2, 12)
        with self.assertRaises(ValueError):
            pcm_bytes(1, 44100, 2, 16.0)
        with self.assertRaises(ValueError):
            pcm_bytes(1, 44100, 0, 16)
        with self.assertRaises(ValueError):
            pcm_bytes(float("inf"), 44100, 2, 16)


# {"責務":{"TestSecondsFromBytes":"バイト数から秒を求める逆換算の試験"},
#  "処理":["正常系を確かめる","往復で元の値に戻ることを確かめる","不正入力を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
class TestSecondsFromBytes(unittest.TestCase):
    # {"責務":{"test_one_second_cd":"176400 バイトが 44100Hz・2ch・16bit の 1 秒になる"},
    #  "処理":["seconds_from_bytes を呼ぶ","1.0 に近いことを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_one_second_cd(self):
        self.assertAlmostEqual(seconds_from_bytes(176400, 44100, 2, 16), 1.0)

    # {"責務":{"test_round_trip":"秒→バイト→秒で元の時間に戻る"},
    #  "処理":["pcm_bytes で換算し、seconds_from_bytes で戻す","元の秒に近いことを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_round_trip(self):
        for secs in (0.5, 1, 2.25, 10):
            n = pcm_bytes(secs, 44100, 2, 16)
            self.assertAlmostEqual(seconds_from_bytes(n, 44100, 2, 16), secs, places=6)

    # {"責務":{"test_bytes_round_trip":"バイト→秒→バイトで元のバイト数に戻る（フレーム単位）"},
    #  "処理":["フレームの倍数のバイト数を秒に換算し、pcm_bytes で戻す","元のバイト数と一致することを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_bytes_round_trip(self):
        for n in (0, 4, 176400, 4 * 12345):
            secs = seconds_from_bytes(n, 44100, 2, 16)
            self.assertEqual(pcm_bytes(secs, 44100, 2, 16), n)

    # {"責務":{"test_invalid":"フレームの倍数でない・負・不正な引数を ValueError で拒否する"},
    #  "処理":["端数のバイト数・負のバイト数・小数のバイト数・不正な bits を渡す","ValueError になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_invalid(self):
        with self.assertRaises(ValueError):
            seconds_from_bytes(3, 44100, 2, 16)
        with self.assertRaises(ValueError):
            seconds_from_bytes(-4, 44100, 2, 16)
        with self.assertRaises(ValueError):
            seconds_from_bytes(4.0, 44100, 2, 16)
        with self.assertRaises(ValueError):
            seconds_from_bytes(4, 44100, 2, 20)
        with self.assertRaises(ValueError):
            seconds_from_bytes(4, 0, 2, 16)


# {"責務":{"TestSplitPoints":"区切りの開始秒の一覧を求める関数の試験"},
#  "処理":["割り切れる場合と端数がある場合を確かめる","不正入力を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
class TestSplitPoints(unittest.TestCase):
    # {"責務":{"test_exact":"割り切れる長さでは最後の区切りが全体の手前で止まる"},
    #  "処理":["total 3 秒・step 1 秒で区切る","0,1,2 の 3 点になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_exact(self):
        self.assertEqual(split_points(3, 1), [0.0, 1.0, 2.0])

    # {"責務":{"test_remainder":"端数の区間の開始秒も一覧に含まれる"},
    #  "処理":["total 2.5 秒・step 1 秒で区切る","0,1,2 の 3 点（最後は 0.5 秒の端数）になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_remainder(self):
        self.assertEqual(split_points(2.5, 1), [0.0, 1.0, 2.0])

    # {"責務":{"test_no_drift":"小数の step でも誤差が積み重ならない"},
    #  "処理":["total 1 秒・step 0.1 秒で区切る","10 点・最後が 0.9 になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_no_drift(self):
        pts = split_points(1, 0.1)
        self.assertEqual(len(pts), 10)
        self.assertAlmostEqual(pts[-1], 0.9, places=9)

    # {"責務":{"test_zero_total":"全体が 0 秒なら区切りは空になる"},
    #  "処理":["total 0 で呼ぶ","空の一覧になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_zero_total(self):
        self.assertEqual(split_points(0, 1), [])

    # {"責務":{"test_invalid":"負の全体・0 以下の step・不正な値を ValueError で拒否する"},
    #  "処理":["不正な引数を渡す","ValueError になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_invalid(self):
        with self.assertRaises(ValueError):
            split_points(-1, 1)
        with self.assertRaises(ValueError):
            split_points(3, 0)
        with self.assertRaises(ValueError):
            split_points(3, -1)
        with self.assertRaises(ValueError):
            split_points(3, float("nan"))


if __name__ == "__main__":
    unittest.main()
