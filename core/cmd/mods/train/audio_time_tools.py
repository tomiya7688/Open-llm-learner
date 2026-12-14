# 無圧縮（PCM）の音声のバイト数と時間の相互換算、および指定の秒数で区切る位置の計算（U2405）。
# 圧縮形式（MP3 など）は対象外で、呼び出し側で PCM に直してから渡す。標準ライブラリだけを使う。
# {"責務":{"module":"PCM の標本数・バイト数・秒の換算と、区切りの開始秒の一覧を行う"},
#  "処理":["_check_int: 整数の引数を検査する（bool・小数は拒否）","_check_pos_int: 1 以上の整数を検査する","_check_bits: bits が 8・16・24・32 のみかを検査する","_to_nonneg_dec: 0 以上の有限の数を Decimal にする","duration_s: 標本数から秒を求める","pcm_bytes: 秒から PCM のバイト数を求める","seconds_from_bytes: バイト数から秒を求める","split_points: 区切りの開始秒の一覧を求める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

# 利用できる量子化ビット数（1 標本あたりのビット）
ALLOWED_BITS = (8, 16, 24, 32)


# {"責務":{"_check_int":"整数の引数を検査する"},
#  "処理":["bool は整数として扱わない","int 以外（小数・文字列など）を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"検査を通った int",
#  "エラー":{"ValueError":"int でない・bool の場合"}}
def _check_int(value, name):
    # bool は int の一種だが、音声の値としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    return value


# {"責務":{"_check_pos_int":"1 以上の整数を検査する"},
#  "処理":["_check_int で整数として検査する","1 未満を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"1 以上の int",
#  "エラー":{"ValueError":"整数でない・1 未満の場合"}}
def _check_pos_int(value, name):
    _check_int(value, name)
    # 標本数・サンプルレート・チャンネル数は 0 では換算できないので 1 以上にする
    if value < 1:
        raise ValueError(f"{name} は 1 以上で指定してください")
    return value


# {"責務":{"_check_bits":"量子化ビット数が 8・16・24・32 のいずれかかを検査する"},
#  "処理":["_check_int で整数として検査する","ALLOWED_BITS に含まれない値を拒否する"],
#  "引数":{"bits":"1 標本あたりのビット数"},
#  "戻り値":"検査を通った int",
#  "エラー":{"ValueError":"整数でない・8・16・24・32 以外の場合"}}
def _check_bits(bits):
    _check_int(bits, "bits")
    if bits not in ALLOWED_BITS:
        raise ValueError("bits は 8・16・24・32 のいずれかで指定してください")
    return bits


# {"責務":{"_to_nonneg_dec":"0 以上の有限の数を Decimal にする"},
#  "処理":["bool を数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","数として読めない・有限でない・負の値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"0 以上の有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない・負の値の場合"}}
def _to_nonneg_dec(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} は数で指定してください")
    if isinstance(value, Decimal):
        d = value
    elif isinstance(value, int):
        d = Decimal(value)
    elif isinstance(value, float):
        # repr なら 0.1 が 0.1 のまま Decimal になる（二進の誤差が入らない）
        d = Decimal(repr(value))
    elif isinstance(value, str):
        try:
            d = Decimal(value)
        except InvalidOperation:
            raise ValueError(f"{name} を数として読めません") from None
    else:
        raise ValueError(f"{name} は数で指定してください")
    # inf・nan は換算に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    if d < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return d


# {"責務":{"duration_s":"標本数とサンプルレートから秒を求める"},
#  "処理":["標本数とサンプルレートを 1 以上の整数として検査する","標本数をサンプルレートで割る"],
#  "引数":{"samples":"標本数（1 以上の整数）","sample_rate":"サンプルレート（Hz、1 以上の整数）"},
#  "戻り値":"秒（float）",
#  "エラー":{"ValueError":"整数でない・1 未満の場合"}}
def duration_s(samples, sample_rate):
    _check_pos_int(samples, "samples")
    _check_pos_int(sample_rate, "sample_rate")
    return samples / sample_rate


# {"責務":{"_frame_bytes":"1 フレーム（全チャンネルの 1 標本）のバイト数を求める"},
#  "処理":["チャンネル数とビット数を検査する","チャンネル数 × ビット数 ÷ 8 を返す"],
#  "引数":{"channels":"チャンネル数（1 以上の整数）","bits":"ビット数（8・16・24・32）"},
#  "戻り値":"1 フレームのバイト数（int）",
#  "エラー":{"ValueError":"channels が 1 未満、または bits が不正な場合"}}
def _frame_bytes(channels, bits):
    _check_pos_int(channels, "channels")
    _check_bits(bits)
    return channels * bits // 8


# {"責務":{"pcm_bytes":"秒から PCM のバイト数を求める"},
#  "処理":["引数を検査する","秒に標本レートを掛けて最も近い整数の標本数にする（小数第 1 位で四捨五入）","標本数に 1 フレームのバイト数を掛ける"],
#  "引数":{"seconds":"秒（0 以上の有限の数）","sample_rate":"サンプルレート（Hz、1 以上の整数）","channels":"チャンネル数（1 以上の整数）","bits":"ビット数（8・16・24・32）"},
#  "戻り値":"PCM のバイト数（int）",
#  "エラー":{"ValueError":"秒が数でない・負・有限でない場合、または他の引数が不正な場合"}}
def pcm_bytes(seconds, sample_rate, channels, bits):
    secs = _to_nonneg_dec(seconds, "seconds")
    _check_pos_int(sample_rate, "sample_rate")
    frame = _frame_bytes(channels, bits)
    # 標本数は整数にする必要があるので、四捨五入で最も近い標本数に揃える
    samples = int((secs * sample_rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return samples * frame


# {"責務":{"seconds_from_bytes":"PCM のバイト数から秒を求める（pcm_bytes の逆換算）"},
#  "処理":["引数を検査する","バイト数が 1 フレームのバイト数の倍数であることを確かめる","フレーム数をサンプルレートで割る"],
#  "引数":{"nbytes":"PCM のバイト数（0 以上の整数、フレームの倍数）","sample_rate":"サンプルレート（Hz、1 以上の整数）","channels":"チャンネル数（1 以上の整数）","bits":"ビット数（8・16・24・32）"},
#  "戻り値":"秒（float）",
#  "エラー":{"ValueError":"nbytes が整数でない・負の場合、フレームの倍数でない場合、または他の引数が不正な場合"}}
def seconds_from_bytes(nbytes, sample_rate, channels, bits):
    _check_int(nbytes, "nbytes")
    if nbytes < 0:
        raise ValueError("nbytes は 0 以上で指定してください")
    _check_pos_int(sample_rate, "sample_rate")
    frame = _frame_bytes(channels, bits)
    # 途中で切れた標本は時間として正しく換算できないので拒否する
    if nbytes % frame != 0:
        raise ValueError(f"nbytes は 1 フレーム（{frame} バイト）の倍数で指定してください")
    return (nbytes // frame) / sample_rate


# {"責務":{"split_points":"指定の長さで区切る開始秒の一覧を求める（最後の端数も含む）"},
#  "処理":["引数を検査する","0 から step_s ずつ進め、total_s 未満の開始秒を並べる","total_s が 0 の場合は空の一覧を返す"],
#  "引数":{"total_s":"全体の秒（0 以上の有限の数）","step_s":"区切りの長さ（秒、0 より大きい有限の数）"},
#  "戻り値":"開始秒の float の一覧（昇順）",
#  "エラー":{"ValueError":"total_s が負・有限でない、または step_s が 0 以下・有限でない場合"}}
def split_points(total_s, step_s):
    total = _to_nonneg_dec(total_s, "total_s")
    step = _to_nonneg_dec(step_s, "step_s")
    if step == 0:
        raise ValueError("step_s は 0 より大きい数で指定してください")
    points = []
    # 整数の番号 i で求めて、誤差が積み重ならないようにする
    i = 0
    while Decimal(i) * step < total:
        points.append(float(Decimal(i) * step))
        i += 1
    return points
