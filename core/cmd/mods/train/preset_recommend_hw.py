#!/usr/bin/env python3
# ハードウェア（RAM・VRAM）と目的から、言語処理のプリセット名を推薦する純粋な計算。外部接続・ファイル入出力は行わない。
# {"責務":{"preset_recommend_hw":"RAM と VRAM の容量と目的の組から、推薦するプリセット名・理由・警告を返す"},"処理":["引数の値を検査する","容量の区分を決める","目的と区分から推薦プリセットを選ぶ","警告の条件を確かめる","理由の文を組み立てる"],"引数":{},"戻り値":{},"副作用":{"なし":"入出力を行わない"}}

import math

# 受け付ける目的の一覧。順序に意味は無い。
# {"責務":{"GOALS":"推薦を受け付ける目的の組"},"フィールド":{"chat":"対話","translate":"翻訳","proofread":"校正","search":"検索","train_small":"小さいモデルの学習"},"補足":["ここに無い目的は ValueError になる"]}
GOALS = ("chat", "translate", "proofread", "search", "train_small")

# 容量の区分の境界。max(RAM, VRAM) がこの値未満かで区分を決める。
# {"責務":{"_TIER_SMALL_LIMIT_GB":"小区分の上限（GB）","_TIER_MEDIUM_LIMIT_GB":"中区分の上限（GB）"},"フィールド":{"small":"8 GB 未満は小","medium":"32 GB 未満は中","large":"それ以上は大"},"補足":["区分の境界を変える時は試験と設計書も合わせて直す"]}
_TIER_SMALL_LIMIT_GB = 8
_TIER_MEDIUM_LIMIT_GB = 32

# RAM がこの値未満なら警告を出す（GB）。
# {"責務":{"_LOW_RAM_WARN_GB":"RAM 不足の警告を出す境界（GB）"},"補足":["どの目的でも同じ境界を使う"]}
_LOW_RAM_WARN_GB = 4

# 学習の目的で GPU メモリが少ないと見なす境界（GB）。
# {"責務":{"_LOW_VRAM_TRAIN_WARN_GB":"学習時の GPU メモリ不足の警告を出す境界（GB）"},"補足":["学習の目的の時だけ使う"]}
_LOW_VRAM_TRAIN_WARN_GB = 8

# 学習の目的でオフロードが必要になる VRAM の境界（GB）。未満なら offload 版を選ぶ。
# {"責務":{"_TRAIN_OFFLOAD_VRAM_GB":"学習でオフロード版を選ぶ VRAM の境界（GB）"},"補足":["この値以上なら通常版を選ぶ"]}
_TRAIN_OFFLOAD_VRAM_GB = 16

# 区分の日本語名。理由の文に使う。
# {"責務":{"_TIER_LABELS":"区分の内部名から日本語の区分名を引く定数表"},"フィールド":{"small":"小規模","medium":"中規模","large":"大規模"},"補足":["表を変える時は理由の試験も合わせて直す"]}
_TIER_LABELS = {
    "small": "小規模",
    "medium": "中規模",
    "large": "大規模",
}

# 目的の日本語名。理由の文に使う。
# {"責務":{"_GOAL_LABELS":"目的の内部名から日本語の目的名を引く定数表"},"フィールド":{"chat":"対話","translate":"翻訳","proofread":"校正","search":"検索","train_small":"小さいモデルの学習"},"補足":["GOALS と同じ項目を持つ"]}
_GOAL_LABELS = {
    "chat": "対話",
    "translate": "翻訳",
    "proofread": "校正",
    "search": "検索",
    "train_small": "小さいモデルの学習",
}

# 目的と区分ごとの推薦プリセット名の表。区分の順は small, medium, large。
# {"責務":{"_PRESET_TABLE":"目的と区分から推薦プリセット名を引く定数表"},"フィールド":{"chat":"chat_small, chat_medium, chat_large","translate":"translate_small, translate_medium","proofread":"proofread_small, proofread_medium","search":"search_index（区分によらない）","train_small":"train_small_offload, train_small_full"},"補足":["translate と proofread は大規模も中規模を使う","search は区分によらず 1 つ"]}
_PRESET_TABLE = {
    "chat": {"small": "chat_small", "medium": "chat_medium", "large": "chat_large"},
    "translate": {"small": "translate_small", "medium": "translate_medium", "large": "translate_medium"},
    "proofread": {"small": "proofread_small", "medium": "proofread_medium", "large": "proofread_medium"},
    "search": {"small": "search_index", "medium": "search_index", "large": "search_index"},
    "train_small": {"small": "train_small_offload", "medium": "train_small_full", "large": "train_small_full"},
}


# {"責務":{"_check_number":"容量の引数が 0 以上の有限な数であることを検査する"},"処理":["bool を先に拒否する","int と float 以外を拒否する","NaN と無限大を拒否する","負の値を拒否する"],"引数":{"name":"エラー表示に使う引数名","value":"検査する値"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"数でない・bool・NaN・無限大・負の値の時"},"補足":["bool は int の子だが容量としては受け付けない"]}
def _check_number(name, value):
    # bool は数値に見えても誤入力の可能性が高いので先に弾く
    if isinstance(value, bool):
        raise ValueError(f"{name} は数値で指定してください（bool は不可）")
    if not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    # NaN と無限大は比較の結果が壊れるので拒否する
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限な数で指定してください")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")


# {"責務":{"_check_goal":"目的が登録済みの値であることを検査する"},"処理":["文字列かどうかを確かめる","GOALS に含まれるかを確かめる"],"引数":{"goal":"検査する目的"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"目的が文字列でない・登録されていない時"},"補足":[]}
def _check_goal(goal):
    # 文字列以外は比較の前に拒否する
    if not isinstance(goal, str) or goal not in GOALS:
        raise ValueError(f"goal は {', '.join(GOALS)} のいずれかで指定してください")


# {"責務":{"_tier_of":"RAM と VRAM の大きい方から容量の区分を決める"},"処理":["RAM と VRAM の大きい方を求める","小・中・大の境界と比べて区分名を返す"],"引数":{"ram_gb":"メモリ容量（GB）","vram_gb":"GPU メモリ容量（GB）"},"戻り値":{"str":"small, medium, large のいずれか"},"副作用":{},"エラー":{},"補足":["検査済みの値を前提とする"]}
def _tier_of(ram_gb, vram_gb):
    # 大きい方の容量で区分を決める（GPU だけ大きい環境も候補に入れるため）
    biggest = max(ram_gb, vram_gb)
    if biggest < _TIER_SMALL_LIMIT_GB:
        return "small"
    if biggest < _TIER_MEDIUM_LIMIT_GB:
        return "medium"
    return "large"


# {"責務":{"_warnings_of":"容量と目的から警告文の一覧を作る"},"処理":["RAM が少ない時の警告を入れる","学習で GPU メモリが少ない時の警告を入れる"],"引数":{"ram_gb":"メモリ容量（GB）","vram_gb":"GPU メモリ容量（GB）","goal":"検査済みの目的"},"戻り値":{"list":"警告文の一覧（無い時は空）"},"副作用":{},"エラー":{},"補足":["警告の順は RAM、GPU の順"]}
def _warnings_of(ram_gb, vram_gb, goal):
    # 警告は推薦を変えず、利用者へ注意を伝えるためだけに付ける
    warnings = []
    if ram_gb < _LOW_RAM_WARN_GB:
        warnings.append("メモリが 4 GB より少ないため、読み込みが遅くなる可能性があります。")
    if goal == "train_small" and vram_gb < _LOW_VRAM_TRAIN_WARN_GB:
        warnings.append("GPU メモリが少ないため、学習は時間がかかります。")
    return warnings


# {"責務":{"_preset_of":"目的と区分から推薦プリセット名を選ぶ"},"処理":["学習の目的は VRAM の大小でオフロード版か通常版かを選ぶ","それ以外は目的と区分の表から名前を引く"],"引数":{"goal":"検査済みの目的","tier":"区分名","vram_gb":"GPU メモリ容量（GB）"},"戻り値":{"str":"推薦するプリセット名"},"副作用":{},"エラー":{},"補足":["表に無い組み合わせは無い前提とする"]}
def _preset_of(goal, tier, vram_gb):
    # 学習だけは区分ではなく GPU メモリの量で選ぶ
    if goal == "train_small":
        if vram_gb < _TRAIN_OFFLOAD_VRAM_GB:
            return "train_small_offload"
        return "train_small_full"
    return _PRESET_TABLE[goal][tier]


# {"責務":{"recommend":"RAM・VRAM の容量と目的から、推薦するプリセット名と理由と警告を返す"},"処理":["容量と目的の値を検査する","容量の区分を決める","区分と目的から推薦プリセットを選ぶ","警告の一覧を作る","区分と目的を並べた理由の文を作る","プリセット・理由・警告の辞書を返す"],"引数":{"ram_gb":"メモリ容量（GB）。0 以上の有限な数","vram_gb":"GPU メモリ容量（GB）。0 以上の有限な数","goal":"GOALS のいずれか"},"戻り値":{"dict":"preset（str）、reason（日本語の文）、warnings（str の list）を持つ辞書"},"副作用":{"なし":"入出力を行わず、呼び出しごとに新しい辞書を返す"},"エラー":{"ValueError":"容量が数でない・bool・NaN・無限大・負の値の時、または goal が未登録の時"},"補足":["警告の有無は推薦プリセットを変えない"]}
def recommend(ram_gb, vram_gb, goal):
    # 値の検査を先に全て行い、不正な入力で中途半端な結果を返さないようにする
    _check_number("ram_gb", ram_gb)
    _check_number("vram_gb", vram_gb)
    _check_goal(goal)

    tier = _tier_of(ram_gb, vram_gb)
    preset = _preset_of(goal, tier, vram_gb)
    reason = (
        f"RAM {ram_gb} GB・VRAM {vram_gb} GB は{_TIER_LABELS[tier]}の区分です。"
        f"目的「{_GOAL_LABELS[goal]}」に合わせて {preset} を推薦します。"
    )
    return {
        "preset": preset,
        "reason": reason,
        "warnings": _warnings_of(ram_gb, vram_gb, goal),
    }


# {"責務":{"preset_table":"目的ごとに、取りうる推薦プリセットの一覧を返す"},"処理":["定数表の内容を新しい辞書へ複写する","各目的の候補を区分順に並べ、重複を除いた新しい list にする"],"引数":{},"戻り値":{"dict":"目的（str）から候補プリセット名の list への辞書"},"副作用":{"なし":"呼び出し側が返り値を書き換えても内部の表は変わらない"},"エラー":{},"補足":["候補の順は small, medium, large の区分順で、同じ名前は一度だけ入る"]}
def preset_table():
    # 内部の表を直接渡すと呼び出し側の書き換えで壊れるため、複写して返す
    table = {}
    for goal in GOALS:
        # dict.fromkeys で区分順を保ったまま重複を除く
        table[goal] = list(dict.fromkeys(_PRESET_TABLE[goal].values()))
    return table
