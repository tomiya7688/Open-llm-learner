# wav_summary.summarize_wav の試験（U1913）。
# {"責務":{"module":"テスト内で最小の WAV を組み立て、要約の各値・長さの計算・不正な入力の拒否を確かめる"},
#  "処理":["WAV 組み立て補助（fmt・data・任意のチャンク）","要約の値と長さ（秒）の確認","RIFF でない・切れた入力・data や fmt の欠落・mp3 形式の拒否"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし（すべてメモリ上で組み立てる）"}}
import struct
import unittest

from wav_summary import summarize_wav


# {"責務":{"_chunk":"ID・サイズ・中身から一つのチャンクのバイト列を作る（奇数長には詰め物を付ける）"},
#  "引数":{"cid":"チャンク ID（4 バイト）","body":"中身のバイト列"},"戻り値":"チャンクのバイト列"}
def _chunk(cid, body):
    pad = b"\x00" if len(body) % 2 else b""
    return cid + struct.pack("<I", len(body)) + body + pad


# {"責務":{"_fmt":"PCM の fmt チャンクの中身を作る"},
#  "引数":{"tag":"形式コード","channels":"チャンネル数","rate":"サンプリング周波数","bits":"ビット深度"},
#  "戻り値":"fmt チャンクの中身（16 バイト）"}
def _fmt(channels, rate, bits, tag=1):
    block_align = channels * bits // 8
    return struct.pack("<HHIIHH", tag, channels, rate, rate * block_align, block_align, bits)


# {"責務":{"_wav":"RIFF/WAVE の全体を組み立てる（チャンクを順に連結する）"},
#  "引数":{"chunks":"チャンクのバイト列のリスト"},"戻り値":"WAV のバイト列（RIFF サイズ欄は実際の長さ）"}
def _wav(*chunks):
    body = b"WAVE" + b"".join(chunks)
    return b"RIFF" + struct.pack("<I", len(body)) + body


# {"責務":{"_pcm16_stereo_44k":"16 ビット・2 チャンネル・44100 Hz・1 秒分の無音の WAV を作る"},
#  "戻り値":"WAV のバイト列"}
def _pcm16_stereo_44k():
    return _wav(_chunk(b"fmt ", _fmt(2, 44100, 16)), _chunk(b"data", b"\x00" * (44100 * 2 * 2)))


class SummarizeWavTest(unittest.TestCase):
    # {"責務":{"test_basic_values":"fmt の各値（チャンネル数・周波数・ビット深度）がそのまま返ることを確かめる"}}
    def test_basic_values(self):
        info = summarize_wav(_pcm16_stereo_44k())
        self.assertEqual(info["channels"], 2)
        self.assertEqual(info["sample_rate"], 44100)
        self.assertEqual(info["bits_per_sample"], 16)
        self.assertAlmostEqual(info["seconds"], 1.0)

    # {"責務":{"test_seconds_from_block_align":"長さは data の大きさ÷ブロック長÷周波数で求まることを確かめる（8 ビット・モノラル）"}}
    def test_seconds_from_block_align(self):
        # 8000 Hz・8 ビット・モノラルのブロック長は 1 バイト。標本 4000 個は 0.5 秒
        wav = _wav(_chunk(b"fmt ", _fmt(1, 8000, 8)), _chunk(b"data", b"\x80" * 4000))
        info = summarize_wav(wav)
        self.assertEqual(info["channels"], 1)
        self.assertEqual(info["sample_rate"], 8000)
        self.assertEqual(info["bits_per_sample"], 8)
        self.assertAlmostEqual(info["seconds"], 0.5)

    # {"責務":{"test_length_with_partial_block":"ブロック長に満たない端数の標本は切り捨てられることを確かめる"}}
    def test_length_with_partial_block(self):
        # 16 ビット・2 チャンネル（ブロック長 4 バイト）。10 バイトは 2 標本分（端数 2 バイトは捨てる）
        wav = _wav(_chunk(b"fmt ", _fmt(2, 10, 16)), _chunk(b"data", b"\x00" * 10))
        self.assertAlmostEqual(summarize_wav(wav)["seconds"], 0.2)

    # {"責務":{"test_odd_chunk_padding_skipped":"奇数長のチャンクの詰め物を飛ばして data を見つけることを確かめる"}}
    def test_odd_chunk_padding_skipped(self):
        # LIST チャンクは 3 バイト（詰め物 1 バイトあり）。その後の fmt と data を正しく読めること
        wav = _wav(
            _chunk(b"LIST", b"abc"),
            _chunk(b"fmt ", _fmt(1, 1000, 16)),
            _chunk(b"data", b"\x00" * 2000),
        )
        info = summarize_wav(wav)
        self.assertEqual(info["sample_rate"], 1000)
        self.assertAlmostEqual(info["seconds"], 1.0)

    # {"責務":{"test_extensible_pcm_accepted":"拡張形式でも SubFormat が PCM なら受け付けることを確かめる"}}
    def test_extensible_pcm_accepted(self):
        fmt = struct.pack("<HHIIHHHHI", 0xFFFE, 1, 8000, 16000, 2, 16, 22, 16, 4)
        fmt += struct.pack("<H", 1) + b"\x00" * 14  # SubFormat の先頭 2 バイトは PCM（1）
        info = summarize_wav(_wav(_chunk(b"fmt ", fmt), _chunk(b"data", b"\x00" * 8000)))
        self.assertEqual(info["bits_per_sample"], 16)
        self.assertAlmostEqual(info["seconds"], 0.5)

    # {"責務":{"test_rejects_non_riff":"RIFF/WAVE でない入力（署名違い・AVI など）を ValueError にすることを確かめる"}}
    def test_rejects_non_riff(self):
        wav = _pcm16_stereo_44k()
        with self.assertRaises(ValueError):
            summarize_wav(b"RIFX" + wav[4:])
        with self.assertRaises(ValueError):
            summarize_wav(wav[:8] + b"AVI " + wav[12:])
        with self.assertRaises(ValueError):
            summarize_wav(b"")
        with self.assertRaises(ValueError):
            summarize_wav(b"hello, this is not audio at all")

    # {"責務":{"test_rejects_truncated_data":"data の中身が途中で切れた入力を ValueError にすることを確かめる"}}
    def test_rejects_truncated_data(self):
        wav = _pcm16_stereo_44k()
        with self.assertRaises(ValueError):
            summarize_wav(wav[:-100])

    # {"責務":{"test_rejects_truncated_header":"チャンクのヘッダや fmt の中身が途中で切れた入力を ValueError にすることを確かめる"}}
    def test_rejects_truncated_header(self):
        fmt_chunk = _chunk(b"fmt ", _fmt(1, 8000, 8))
        # RIFF ヘッダの直後で 3 バイトだけ残す（チャンクのヘッダが完結しない）
        with self.assertRaises(ValueError):
            summarize_wav(_wav()[:12] + b"fmt")
        # fmt の中身が 10 バイトしかない
        with self.assertRaises(ValueError):
            summarize_wav(_wav(_chunk(b"fmt ", _fmt(1, 8000, 8)[:10]), _chunk(b"data", b"\x00")))
        # fmt チャンク自体の途中で切れている
        with self.assertRaises(ValueError):
            summarize_wav(_wav(fmt_chunk[:-4]))

    # {"責務":{"test_rejects_missing_data_chunk":"data チャンクが無い入力を ValueError にすることを確かめる"}}
    def test_rejects_missing_data_chunk(self):
        with self.assertRaises(ValueError):
            summarize_wav(_wav(_chunk(b"fmt ", _fmt(1, 8000, 8))))

    # {"責務":{"test_rejects_missing_fmt_chunk":"fmt チャンクが無い入力を ValueError にすることを確かめる"}}
    def test_rejects_missing_fmt_chunk(self):
        with self.assertRaises(ValueError):
            summarize_wav(_wav(_chunk(b"data", b"\x00" * 100)))

    # {"責務":{"test_rejects_compressed_format":"mp3（形式コード 0x0055）など PCM 以外を ValueError にすることを確かめる"}}
    def test_rejects_compressed_format(self):
        mp3_wav = _wav(_chunk(b"fmt ", _fmt(2, 44100, 16, tag=0x0055)), _chunk(b"data", b"\x00" * 400))
        with self.assertRaises(ValueError):
            summarize_wav(mp3_wav)


if __name__ == "__main__":
    unittest.main()
