# VRAM の上限（要求の vram_gb）を学習の前に確かめる門番（Z224）。上限を超える見積もりなら学習を始めない。
# {"責務":{"module":"要求の vram_gb を上限として読み、設定から見積もった VRAM 使用量（GB）と比べる。上限を超える時は学習の開始前に ValueError で止める"},
#  "処理":["estimate_vram_gb: 既存の hardware.estimate_train_bytes（重み・Adam・勾配・活性化の概算）をバイトで受け、1e9 で割って GB にする","check_vram_limit: 上限の有無と値を検査し、見積もりと比べる"],
#  "補足":"見積もりは hardware.estimate_train_bytes をそのまま使う（既存の見積もりを再利用。重みは float32 の 4 バイトで数える）。GB は 10 の 9 乗バイトとする。"}

BYTES_PER_GB = 1_000_000_000  # GB を 10 の 9 乗バイトとして換算する


# {"責務":{"estimate_vram_gb":"設定から学習に要る VRAM 使用量のおおよその GB を返す（概算で、実測値ではない）"},
#  "処理":["hardware.estimate_train_bytes(cfg) で概算のバイト数を得る","BYTES_PER_GB で割り、float にする"],
#  "引数":{"cfg":"学習設定（d_model・n_layer・vocab_merges・arch・batch_size・context を読む）"},
#  "戻り値":{"gb":"概算の GB（float）"},
#  "エラー":"設定の値が数として使えない時は hardware.estimate_train_bytes が例外を出す（ここでは握り潰さない）"}
def estimate_vram_gb(cfg):
    import hardware  # 循環 import と読込みの重さを避けるため、呼ばれた時だけ読む
    return float(hardware.estimate_train_bytes(cfg)) / BYTES_PER_GB


# {"責務":{"check_vram_limit":"要求の vram_gb（上限）と見積もりを比べ、上限を超えるなら学習を始めないよう ValueError を出す"},
#  "処理":["req に vram_gb が無い、または None なら None を返す（上限なし）","vram_gb が有限の正の数（bool を除く）でなければ ValueError","estimate_gb が None なら None を返す（比べる見積もりが無い）","estimate_gb が vram_gb より大きければ、両方の数を含む日本語の ValueError","それ以外は None を返す"],
#  "引数":{"req":"学習の要求の辞書（vram_gb を読む）","estimate_gb":"見積もりの GB（float）。無い時は None"},
#  "戻り値":"None（学習を続ける）",
#  "エラー":{"ValueError":"vram_gb が 0 以下・数でない・有限でない時、または見積もりが上限を超える時"},
#  "副作用":"なし（学習は始めず、例外で呼び出し元へ知らせる）"}
def check_vram_limit(req, estimate_gb):
    if not isinstance(req, dict) or req.get("vram_gb") is None:
        return None
    limit = req["vram_gb"]
    is_number = isinstance(limit, (int, float)) and not isinstance(limit, bool)
    if not is_number or not (limit == limit) or limit in (float("inf"), float("-inf")) or limit <= 0:
        raise ValueError("VRAM の上限は 0 より大きい数で指定してください")
    if estimate_gb is None:
        return None
    if estimate_gb > limit:
        raise ValueError(
            f"推定の VRAM 使用量 {estimate_gb:.2f} GB が上限 {float(limit):.2f} GB を超えるため、学習を始めません"
        )
    return None
