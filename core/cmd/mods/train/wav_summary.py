# 音声（WAV）のヘッダだけを読んで要約を返す（U1913）。
# {"責務":{"module":"RIFF/WAVE の fmt チャンクと data チャンクの大きさから、チャンネル数・サンプリング周波数・ビット深度・長さ（秒）を求める。音声の標本は読まない"},
#  "処理":["summarize_wav: 先頭が RIFF/WAVE か確かめ、チャンクを順に読んで fmt と data を探す","対象外（mp3 など）・欠落・途中で切れた入力は ValueError"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし（標準ライブラリ struct だけを使う）"}}
import struct

_RIFF = b"RIFF"
_WAVE = b"WAVE"
_FMT = b"fmt "
_DATA = b"data"
_HEADER_LEN = 12          # RIFF ヘッダ（"RIFF" + サイズ + "WAVE"）の長さ
_CHUNK_HEADER_LEN = 8     # チャンクの ID（4 バイト）とサイズ（4 バイト）の長さ
_FMT_MIN_LEN = 16         # fmt チャンクの最小の長さ（PCM の場合）
_EXT_SUBFORMAT_END = 26   # WAVE_FORMAT_EXTENSIBLE の SubFormat の先頭 2 バイトまでの長さ
_TAG_PCM = 0x0001         # 非圧縮の整数 PCM
_TAG_IEEE_FLOAT = 0x0003  # 非圧縮の浮動小数点
_TAG_EXTENSIBLE = 0xFFFE  # 拡張形式（実際の形式は SubFormat に入る）


# {"責務":{"summarize_wav":"WAV のヘッダを読み、チャンネル数・サンプリング周波数・ビット深度・長さ（秒）を返す"},
#  "処理":["RIFF/WAVE の署名を確かめる","チャンクを先頭から走査し、fmt と data の両方を見つけたら止める","fmt から形式・チャンネル数・周波数・ビット深度・ブロック長を取り出す","data の大きさをブロック長で割って標本数を求め、周波数で割って秒にする"],
#  "引数":{"data":"WAV ファイル全体のバイト列（bytes・bytearray・memoryview のいずれか）"},
#  "戻り値":{"channels":"チャンネル数（整数）","sample_rate":"サンプリング周波数（Hz、整数）","bits_per_sample":"ビット深度（整数）","seconds":"長さ（秒、浮動小数点。端数の標本は切り捨て）"},
#  "エラー":"RIFF/WAVE でない・fmt か data が無い・チャンクが途中で切れている・PCM と IEEE float 以外（mp3 など）・値が不正のときは ValueError",
#  "補足":"RIFF ヘッダのサイズ欄は信用せず、実際に渡されたバイト列の範囲だけを読む。音声の標本には触れない"}
def summarize_wav(data):
    buf = bytes(data)
    # 先頭の署名を確かめる（RIFF でない・WAVE でない入力はここで弾く）
    if len(buf) < _HEADER_LEN or buf[0:4] != _RIFF or buf[8:12] != _WAVE:
        raise ValueError("RIFF/WAVE ではありません")

    fmt_body = None   # fmt チャンクの中身（見つかるまで None）
    data_size = None  # data チャンクの大きさ（見つかるまで None）
    pos = _HEADER_LEN
    while fmt_body is None or data_size is None:
        if pos >= len(buf):
            break  # 残りのチャンクが無い
        if pos + _CHUNK_HEADER_LEN > len(buf):
            raise ValueError("チャンクのヘッダが途中で切れています")
        chunk_id, size = struct.unpack_from("<4sI", buf, pos)
        body = pos + _CHUNK_HEADER_LEN
        if body + size > len(buf):
            raise ValueError("チャンク %r が途中で切れています" % chunk_id)
        if chunk_id == _FMT and fmt_body is None:
            fmt_body = buf[body:body + size]
        elif chunk_id == _DATA and data_size is None:
            data_size = size
        # チャンクは偶数バイト境界に揃えられる（奇数長のときは 1 バイトの詰め物がある）
        pos = body + size + (size & 1)

    if fmt_body is None:
        raise ValueError("fmt チャンクがありません")
    if data_size is None:
        raise ValueError("data チャンクがありません")
    if len(fmt_body) < _FMT_MIN_LEN:
        raise ValueError("fmt チャンクが途中で切れています")

    tag, channels, sample_rate, _byte_rate, block_align, bits = struct.unpack_from("<HHIIHH", fmt_body, 0)
    # 拡張形式は実際の形式を SubFormat（先頭 2 バイト）から読む
    if tag == _TAG_EXTENSIBLE:
        if len(fmt_body) < _EXT_SUBFORMAT_END:
            raise ValueError("拡張形式の fmt チャンクが途中で切れています")
        tag = struct.unpack_from("<H", fmt_body, 24)[0]
    # mp3 などの圧縮形式はヘッダだけでは長さを正しく求められないので対象外
    if tag not in (_TAG_PCM, _TAG_IEEE_FLOAT):
        raise ValueError("PCM と IEEE float 以外の形式は対象外です（形式コード 0x%04X）" % tag)
    if channels < 1 or sample_rate < 1 or block_align < 1 or bits < 1:
        raise ValueError("fmt チャンクの値が不正です")

    # 標本の数は data の大きさをブロック長で割ったもの（端数は切り捨て）
    frames = data_size // block_align
    return {
        "channels": channels,
        "sample_rate": sample_rate,
        "bits_per_sample": bits,
        "seconds": frames / sample_rate,
    }
