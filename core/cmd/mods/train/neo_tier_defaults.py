# Neo の資源階層（tier）ごとの既定の層配置と実行モードを返す純粋な関数。ファイル I/O やネットワークは使わない。標準ライブラリのみ。
# 判断: tier は仕様どおり 4 種類だけ受け付け、それ以外は ValueError にする
# 判断: 戻り値は毎回新しい辞書にし、呼び出し側が変えても既定の表には影響させない

# 階層ごとの既定値の表。値は仕様の対応表と一致させる
_TIER_TABLE = {
    "cpu_only": {"layers": "MMMG", "mode": "idle"},
    "gpu_low": {"layers": "MMMW MMMG", "mode": "idle"},
    "gpu_mid": {"layers": "MMMW MMMG", "mode": "idle"},
    "gpu_high": {"layers": "MMMW MMMG MMMW MMMG", "mode": "full"},
}


# {"責務":{"tier_defaults":"資源の階層名から既定の層配置と実行モードを返す"},
#  "処理":["tier が文字列か確かめ、違えば TypeError にする","tier が 4 種類のどれかか確かめ、違えば ValueError にする","既定の表から該当の値を複製して返す"],
#  "引数":{"tier":"資源の階層名。cpu_only・gpu_low・gpu_mid・gpu_high のいずれか"},
#  "戻り値":{"layers":"層の並び（例: MMMW MMMG）","mode":"実行モード（idle または full）"},
#  "副作用":"なし（既定の表は変えず、戻り値は新しい辞書）",
#  "エラー":{"TypeError":"tier が文字列でない時","ValueError":"tier が 4 種類のどれでもない時（空文字を含む）"},
#  "補足":["空文字の tier も未知の値として ValueError にする"]}
def tier_defaults(tier):
    # 型違いは綴りの間違いと区別するため、先に TypeError で止める
    if not isinstance(tier, str):
        raise TypeError("tier は文字列で指定してください")

    # 未知の階層（空文字を含む）は既定値が無いので ValueError にする
    if tier not in _TIER_TABLE:
        raise ValueError("未知の tier です: " + repr(tier))

    # 表の値を複製して返し、呼び出し側の変更が表に残らないようにする
    entry = _TIER_TABLE[tier]
    return {"layers": entry["layers"], "mode": entry["mode"]}
