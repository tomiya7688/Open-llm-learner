# TAH と同じパラメータ数になる全体注意だけ（G のみ）の基準モデル設定を作る純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 基準は層の数・文脈長・頭の次元を TAH のまま使い、配置を全て G にして頭の数だけを 1〜64 で探す（設計の指定）
# 判断: 差が同じ候補は、頭の数が小さい方を選ぶ（探索を 1 から順に行い、厳密に小さい時だけ入れ替えるため）
# 判断: difference は 基準の総数 − TAH の総数 の符号付きの値とする（どちらが多いかが分かるように）

from tah_param_count import estimate_params

_HEADS_MIN = 1
_HEADS_MAX = 64


# {"責務":{"_dense_pattern":"層の数だけ G を並べた配置の文字列を作る（4 層ごとに空白で区切る）"},
#  "引数":{"n_layers":"層の数（1 以上の整数）"},
#  "戻り値":"全体注意だけの配置の文字列（例 \"GGGG GGGG\"）",
#  "副作用":"なし",
#  "エラー":"なし（呼び出し側で検査済みの値を前提とする）"}
def _dense_pattern(n_layers):
    letters = "G" * n_layers
    groups = [letters[i:i + 4] for i in range(0, n_layers, 4)]
    return " ".join(groups)


# {"責務":{"match_dense_config":"TAH と総パラメータ数が最も近い、全体注意だけの設定を選ぶ"},
#  "処理":["設定が辞書か確かめる","estimate_params で TAH の総パラメータ数を求める（設定の不正は ValueError）","配置を全て G にした設定を作り、頭の数を 1〜64 で順に試す","各候補の総パラメータ数を求め、TAH との差が最も小さいものを選ぶ（同じ差なら頭の数が小さい方）","選んだ設定、TAH の総数、基準の総数、差を返す"],
#  "引数":{"tah_config":"TAH の設定辞書（tah_config の必須キーと vocab を含む）"},
#  "戻り値":{"config":"全体注意だけの設定辞書","target_params":"TAH の総パラメータ数","baseline_params":"基準の総パラメータ数","difference":"基準の総数 − TAH の総数（符号付き）"},
#  "副作用":"なし（入力の辞書は書き換えず、コピーを作る）",
#  "エラー":{"TypeError":"tah_config が辞書でない時（estimate_params から伝わる）","ValueError":"TAH の設定に問題がある時、vocab が無い時（estimate_params から伝わる）"},
#  "補足":["head_dim は元の値のまま使う","候補が 1〜64 の中で一つも有効にならない時は、estimate_params の ValueError がそのまま伝わる"]}
def match_dense_config(tah_config):
    if not isinstance(tah_config, dict):
        raise TypeError("tah_config は辞書で指定してください")

    # TAH の総数（設定に問題があればここで ValueError になる）
    target = estimate_params(tah_config)["total"]
    dense_pattern = _dense_pattern(tah_config["n_layers"])

    best_config = None
    best_total = None
    best_gap = None
    for heads in range(_HEADS_MIN, _HEADS_MAX + 1):
        candidate = dict(tah_config)
        candidate["heads"] = heads
        candidate["pattern"] = dense_pattern
        total = estimate_params(candidate)["total"]
        gap = abs(total - target)
        # 厳密に小さい時だけ入れ替えるので、同じ差なら頭の数が小さい方が残る
        if best_gap is None or gap < best_gap:
            best_gap = gap
            best_total = total
            best_config = candidate

    return {
        "config": best_config,
        "target_params": target,
        "baseline_params": best_total,
        "difference": best_total - target,
    }
