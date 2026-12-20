#!/usr/bin/env python3
# ハードウェア区分と目的から、小さいモデルのプリセット名を推薦する純粋な計算。外部接続・ファイル入出力は行わない。
# {"責務":{"preset_recommend":"ハードウェア区分と目的の組から、推薦するプリセット名を返す"},"処理":["区分と目的の型を検査する","区分と目的の値が登録済みか検査する","区分の表からプリセット名を引く","目的が classify の時は名前に _classifier を付ける"],"引数":[],"戻り値":[],"副作用":{}}


# 区分ごとの推薦プリセット名の表。キーは 17.2 の区分、値は既定のプリセット名。
# {"責務":{"_TIER_PRESETS":"区分から既定のプリセット名を引く定数表"},"フィールド":{"storage_only":"GPU も RAM も小さい時の名前","cpu_only":"GPU が無い時の名前","low_ram":"RAM が少ない時の名前","gaming":"VRAM が中程度の時の名前","workstation":"VRAM が大きい時の名前"},"補足":["表の値は recommend_preset の戻り値の元になる","表を変える時は試験も合わせて直す"]}
_TIER_PRESETS = {
    "storage_only": "ngram",
    "cpu_only": "ngram",
    "low_ram": "gru",
    "gaming": "small_transformer",
    "workstation": "transformer",
}

# 受け付ける目的の一覧。順序に意味は無い。
# {"責務":{"_GOALS":"推薦を受け付ける目的の集合"},"フィールド":{"chat":"対話","translate":"翻訳","proofread":"校正","classify":"分類（名前に _classifier を付ける）"},"補足":["ここに無い目的は ValueError になる"]}
_GOALS = frozenset({"chat", "translate", "proofread", "classify"})

# 分類の目的の時だけ付ける接尾辞。
# {"責務":{"_CLASSIFIER_SUFFIX":"分類用プリセット名に付ける接尾辞の定数"},"補足":["値は _classifier とする"]}
_CLASSIFIER_SUFFIX = "_classifier"


# {"責務":{"_check_str":"引数が str であることを検査する"},"処理":["str かどうかを確かめる"],"引数":{"name":"エラー表示に使う引数名","value":"検査する値"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"TypeError":"str でない時"},"補足":[]}
def _check_str(name, value):
    # 文字列以外は値の中身を見る前に拒否する
    if not isinstance(value, str):
        raise TypeError(f"{name} は str で指定してください")


# {"責務":{"recommend_preset":"区分と目的の組から、推薦する小さいモデルのプリセット名を返す"},"処理":["tier と goal の型を検査する","tier が区分の表に無ければ ValueError にする","goal が目的の一覧に無ければ ValueError にする","区分の表から既定の名前を引く","目的が classify なら接尾辞を付けて返す"],"引数":{"tier":"hardware_tier の区分（storage_only, cpu_only, low_ram, gaming, workstation のいずれか）","goal":"目的（chat, translate, proofread, classify のいずれか）"},"戻り値":{"preset":"推薦するプリセット名（分類の時は _classifier 付き）"},"副作用":{},"エラー":{"TypeError":"tier か goal が str でない時","ValueError":"tier が未知の区分、または goal が未知の目的の時"},"補足":["外部へ接続せず、表の参照だけで決める","chat・translate・proofread は表の名前をそのまま返す"]}
def recommend_preset(tier: str, goal: str) -> str:
    # 型を先に確かめ、不正な型の値を後段に渡さない
    _check_str("tier", tier)
    _check_str("goal", goal)
    # 区分が表に無ければ未知として拒否する
    if tier not in _TIER_PRESETS:
        raise ValueError(f"未知の区分です: {tier}")
    # 目的が一覧に無ければ未知として拒否する
    if goal not in _GOALS:
        raise ValueError(f"未知の目的です: {goal}")
    # 区分の既定の名前を引く
    preset = _TIER_PRESETS[tier]
    # 分類の時は分類用の名前を返す
    if goal == "classify":
        return preset + _CLASSIFIER_SUFFIX
    return preset
