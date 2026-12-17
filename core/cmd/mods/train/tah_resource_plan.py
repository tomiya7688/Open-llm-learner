# TAH の資源プラン（予算に収まる窓の大きさと KV の精度を選ぶ）の純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 窓の候補は 64〜8192 の 2 冪のうち context 以下のもの。context が 64 未満なら候補は context 自身の 1 つにする（窓が文脈より長くても結果が同じため）
# 判断: ビットの候補は精度の高い順に (16,16), (8,8), (8,4)
# 判断: 予測のメモリ量（predicted_bytes）は重みと KV の合計とする（予算は budget − weight で比べる）
# 判断: 予算に入らない時の設定は、最小の窓と (8,4) の組み合わせにする

from tah_kv_budget import kv_bytes
from tah_layer_pattern import parse_pattern

_WINDOWS = (64, 128, 256, 512, 1024, 2048, 4096, 8192)
# 精度の高い順（キーのビット数, 値のビット数）
_BIT_OPTIONS = ((16, 16), (8, 8), (8, 4))


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_window_candidates":"文脈長以下の窓の候補を、大きい順に作る"},
#  "処理":["_WINDOWS のうち文脈長以下のものを集める","一つも無ければ文脈長自身を候補にする","大きい順に並べて返す"],
#  "引数":{"context":"文脈長（1 以上の整数）"},
#  "戻り値":"窓の候補の一覧（大きい順、空にならない）",
#  "副作用":"なし"}
def _window_candidates(context):
    candidates = [w for w in _WINDOWS if w <= context]
    if not candidates:
        candidates = [context]
    return sorted(candidates, reverse=True)


# {"責務":{"plan":"予算に収まる窓の大きさと KV の精度を選び、予測のメモリ量を返す"},
#  "処理":["引数の型と範囲を確かめる","層の配置が文字列なら層の一覧に直す","予算から重みの分を引き、負になれば ValueError にする","窓を大きい順、精度を高い順に試し、最初に予算に収まった組み合わせを選ぶ","一つも収まらなければ、最小の窓と (8,4) の組み合わせと、必要な最小の量を理由に入れて返す"],
#  "引数":{"budget_bytes":"メモリの予算（バイト）","context":"最大の文脈長（1 以上）","layers":"層の配置（文字列、または M・W・G の一覧）","heads":"頭の数（1 以上）","head_dim":"頭の次元（1 以上）","weight_bytes":"重みの量（バイト、既定 0）"},
#  "戻り値":{"ok":"予算に収まれば True","window":"選んだ窓の大きさ","key_bits":"鍵の精度","value_bits":"値の精度","predicted_bytes":"予測のメモリ量（重みと KV の合計）","reason":"選んだ理由または不足の理由（日本語）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"整数の引数が整数でない時、layers が文字列・一覧のどちらでもない時","ValueError":"予算から重みを引いて負になる時、context・heads・head_dim が 1 未満の時、層の配置が不正な時"},
#  "補足":["窓の大きさを優先し、同じ窓の中で精度を高くする","予算に入らない時は黙って小さくせず、ok を False にして必要な量を示す"]}
def plan(budget_bytes, context, layers, heads, head_dim, weight_bytes=0):
    if not _is_int(budget_bytes):
        raise TypeError("budget_bytes は整数で指定してください")
    if not _is_int(weight_bytes):
        raise TypeError("weight_bytes は整数で指定してください")
    if not _is_int(context):
        raise TypeError("context は整数で指定してください")
    if not _is_int(heads):
        raise TypeError("heads は整数で指定してください")
    if not _is_int(head_dim):
        raise TypeError("head_dim は整数で指定してください")

    if context < 1:
        raise ValueError("context は 1 以上で指定してください")
    if heads < 1:
        raise ValueError("heads は 1 以上で指定してください")
    if head_dim < 1:
        raise ValueError("head_dim は 1 以上で指定してください")
    if weight_bytes < 0:
        raise ValueError("weight_bytes は負でない値で指定してください")

    # 層の配置が文字列なら、層の一覧に直す
    if isinstance(layers, str):
        layers = parse_pattern(layers)["layers"]

    # KV に使える量は、予算から重みの分を引いた残り
    kv_budget = budget_bytes - weight_bytes
    if kv_budget < 0:
        raise ValueError("予算が重みの量より小さいため、KV に使える量がありません")

    # 窓を大きい順、精度を高い順に試し、最初に収まったものを選ぶ
    windows = _window_candidates(context)
    for window in windows:
        for key_bits, value_bits in _BIT_OPTIONS:
            kv = kv_bytes(layers, context, window, heads, head_dim, key_bits, value_bits)["total"]
            if kv <= kv_budget:
                return {
                    "ok": True,
                    "window": window,
                    "key_bits": key_bits,
                    "value_bits": value_bits,
                    "predicted_bytes": weight_bytes + kv,
                    "reason": "予算に収まる設定を選んだ（窓 " + str(window) + "、鍵 " + str(key_bits) + "bit、値 " + str(value_bits) + "bit）",
                }

    # 一つも収まらない時は、最小の窓と最も小さい精度を示し、必要な最小の量を理由に入れる
    window = windows[-1]
    key_bits, value_bits = _BIT_OPTIONS[-1]
    kv = kv_bytes(layers, context, window, heads, head_dim, key_bits, value_bits)["total"]
    need = weight_bytes + kv
    return {
        "ok": False,
        "window": window,
        "key_bits": key_bits,
        "value_bits": value_bits,
        "predicted_bytes": need,
        "reason": "予算が足りない。必要な最小は " + str(need) + " バイト",
    }
