# 損失（nats/token）からバイト当たりのビット数（bits per byte）を換算する（Issue #136 の一部）。
# 外部への通信・ファイルの読み書きは行わない純粋な計算のみを扱う。
# {"責務":{"module":"1 トークン当たりの交差エントロピー損失から bits per byte を換算する"},
#  "処理":["bits_per_byte: 入力を検査し、nats/token をビット換算して 1 バイト当たりに直す"],
#  "補足":"損失は自然対数の交差エントロピーを 1 トークン当たりで平均した値。ln2 で割ると bits/token になり、総トークン数を総バイト数で割ると bits/byte になる。"}
import math


# {"責務":{"bits_per_byte":"自然対数の交差エントロピー損失（nats/token）を bits per byte に換算する"},
#  "処理":["総バイト数と総トークン数が 0 より大きいか確かめる","損失が NaN でなく 0 以上か確かめる","損失を ln2 で割って bits/token にする","bits/token に総トークン数を掛け、総バイト数で割る"],
#  "引数":{"loss_nats_per_token":"1 トークン当たりの平均交差エントロピー損失（nats）","total_bytes":"評価したデータの総バイト数","total_tokens":"評価したデータの総トークン数"},
#  "戻り値":{"bits_per_byte":"バイト当たりのビット数（float）"},
#  "フィールド":"なし",
#  "副作用":"なし",
#  "エラー":"total_bytes が 0 以下、total_tokens が 0 以下、loss が負または NaN の時は ValueError"}
def bits_per_byte(loss_nats_per_token, total_bytes, total_tokens):
    # 0 以下のバイト数・トークン数はゼロ除算や無意味な値になるため拒否する
    if total_bytes <= 0:
        raise ValueError("total_bytes は 0 より大きい必要があります")
    if total_tokens <= 0:
        raise ValueError("total_tokens は 0 より大きい必要があります")
    # NaN は比較で判定できないため、自己比較で検出する
    if loss_nats_per_token != loss_nats_per_token:
        raise ValueError("loss_nats_per_token は NaN にできません")
    # 交差エントロピーは負にならないので、負の損失は入力の誤りとして拒否する
    if loss_nats_per_token < 0:
        raise ValueError("loss_nats_per_token は 0 以上である必要があります")
    # nats を bits に直し、トークン当たりからバイト当たりに換算する
    bits_per_token = loss_nats_per_token / math.log(2)
    return bits_per_token * total_tokens / total_bytes
