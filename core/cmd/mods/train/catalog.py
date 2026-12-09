# 公式カタログの言語モデルの照合表。学習MOD（神経の言語モデル）と線形分類の両方が使う。
# {"責務":{"catalog":"公式カタログの言語モデルの id・版・許される構造（arch）を一つの表で持ち、照合を行う"},
#  "処理":["Recipe の id が表にあるかを見る","表にあれば、arch が許される構造かを確かめる","一致したら id と版を返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

# {"責務":{"CATALOG":"カタログの id と版と許される arch の表（照合の正）"},
#  "処理":["small-decoder-generator（カタログ 6）は transformer と照合する","rnn-gru-lstm（カタログ 16）は lstm と gru と照合する（GRU は同じ節の構造）","linear-tfidf（カタログ 13）は linear-text と照合する"]}
CATALOG = {
    "small-decoder-generator": {"version": 1, "arch": ("transformer",)},
    "rnn-gru-lstm": {"version": 1, "arch": ("lstm", "gru")},
    "linear-tfidf": {"version": 1, "arch": ("linear-text",)},
}


# {"責務":{"match":"Recipe の id が公式カタログの言語モデルなら、その版を返す（arch が許されなければ ValueError）"},
#  "処理":["カタログに無い id は照合しない（None を返す）","カタログの id なら、arch が許される構造かを確かめる","一致したら id と版を返す"],
#  "引数":{"recipe_id":"Recipe の id（無ければ None）","arch":"最終的な構造"},"戻り値":{"match":"id と版の辞書、または None"},
#  "エラー":"カタログの id と arch が食い違う時は ValueError（呼び出し側で入力の誤りにする）"}
def match(recipe_id, arch):
    entry = CATALOG.get(recipe_id)
    if entry is None:
        return None
    if arch not in entry["arch"]:
        raise ValueError(f"Recipe {recipe_id} は arch が {' か '.join(entry['arch'])} の言語モデルです（今の arch は {arch}）")
    return {"id": recipe_id, "version": entry["version"]}
