"""Issue #169 の取捨選択の計算を配信 op として公開するモジュールです。

各 op は issue169_tradeoff の関数を呼び、入力の誤りを利用者向けの ValueError（日本語）にして返します。
学習の状態や外部資源には触れません。
"""

import issue169_tradeoff

# 必要な入力の名前を op ごとに並べます。
_STRATEGY_KEYS = ("bytes_needed", "ram_budget_bytes", "recompute_seconds_per_byte", "disk_seconds_per_byte")
_CACHE_KEYS = ("hits", "lookups")


# {"責務": "params が辞書であり、必要な鍵がすべてあることを確かめる", "処理": ["辞書でなければ TypeError にする", "不足している鍵を集める", "不足があれば ValueError にする"], "引数": {"params": "配信の入力", "keys": "必要な鍵の一覧"}, "戻り値": "なし", "副作用": "なし", "エラー": "辞書でないとき TypeError、鍵が不足するとき ValueError（日本語）"}
def _require_keys(params, keys):
    # 辞書でない入力は型の誤りとして扱う
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")
    # 不足している鍵を一度に示せるように集める
    missing = [key for key in keys if key not in params]
    if missing:
        raise ValueError("不足している入力があります: " + ", ".join(missing))


# {"責務": "保持・再計算・外部退避の戦略と、その合計秒数を返す配信 op です", "処理": ["必要な鍵があるかを確かめる", "choose_strategy で戦略を選ぶ", "total_seconds で合計秒数を求める", "戦略と秒数を辞書にして返す"], "引数": {"params": "bytes_needed・ram_budget_bytes・recompute_seconds_per_byte・disk_seconds_per_byte を持つ辞書"}, "戻り値": "strategy と seconds を持つ辞書", "副作用": "なし", "エラー": "辞書でないとき TypeError、鍵の不足や数値の誤りのとき ValueError（日本語）"}
def run_strategy(params):
    # 入力の形を先に確かめる
    _require_keys(params, _STRATEGY_KEYS)
    strategy = issue169_tradeoff.choose_strategy(
        params["bytes_needed"],
        params["ram_budget_bytes"],
        params["recompute_seconds_per_byte"],
        params["disk_seconds_per_byte"],
    )
    # 選んだ戦略で必要になる秒数を同じ入力から求める
    seconds = issue169_tradeoff.total_seconds(
        strategy,
        params["bytes_needed"],
        params["recompute_seconds_per_byte"],
        params["disk_seconds_per_byte"],
    )
    return {"strategy": strategy, "seconds": seconds}


# {"責務": "キャッシュの命中率を返す配信 op です", "処理": ["hits と lookups の鍵があるかを確かめる", "cache_hit_rate で命中率を求める", "命中率を辞書にして返す"], "引数": {"params": "hits と lookups を持つ辞書"}, "戻り値": "rate を持つ辞書", "副作用": "なし", "エラー": "辞書でないとき TypeError、鍵の不足や値の誤りのとき ValueError（日本語）"}
def run_cache_rate(params):
    # 入力の形を先に確かめる
    _require_keys(params, _CACHE_KEYS)
    rate = issue169_tradeoff.cache_hit_rate(params["hits"], params["lookups"])
    return {"rate": rate}


# 配信 op の一覧です。キーは op 名、値は入力を受け取って結果を返す関数です。
OPS = {
    "utility_strategy": run_strategy,
    "utility_cache_rate": run_cache_rate,
}
