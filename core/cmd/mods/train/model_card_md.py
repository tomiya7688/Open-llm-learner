# モデルカードの Markdown を作る（U3716）。既存の model_card.py（U3203）とは別の、項目の辞書から作る純粋な関数。外部への通信やファイルの読み書きはしない。

# 説明文の項目と、Markdown の見出しの対応（この順に書く）
_SECTIONS = (
    ("base_model", "ベースのモデル"),
    ("purpose", "用途"),
    ("data_summary", "データの概要"),
    ("limits", "制限"),
)
# 必須の項目名（name を含む全て）
_REQUIRED = ("name",) + tuple(key for key, _ in _SECTIONS)


# {"責務":{"_clean_text":"項目の値が空でない str であることを確かめ、前後の空白を除いた文字列を返す"},
#  "処理":["値が str か確かめる","前後の空白を除く","空白だけなら拒否する"],
#  "引数":{"key":"項目名（エラー文用）","value":"項目の値"},"戻り値":{"text":"前後の空白を除いた文字列"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"str でない、または空・空白だけ"}}
def _clean_text(key, value):
    # 項目の値は文字列でなければならない
    if not isinstance(value, str):
        raise ValueError(f"{key} は str である必要があります")
    text = value.strip()
    # 空の項目は説明文に書けないので拒否する
    if not text:
        raise ValueError(f"{key} は空にできません")
    return text


# {"責務":{"model_card_md":"モデルの名前・ベース・用途・データ・制限から、見出しごとに分けた Markdown の説明文を作る"},
#  "処理":["info が dict か確かめる","必須の項目（name・base_model・purpose・data_summary・limits）が全て有るか確かめる",
#          "各項目の値が空でない str か確かめ、前後の空白を除く","名前を大見出しにし、各項目を見出しの下に書く",
#          "Markdown の文字列を返す"],
#  "引数":{"info":"キー name・base_model・purpose・data_summary・limits を持つ dict（値は全て str）"},
#  "戻り値":{"markdown":"モデルカードの Markdown 文字列（末尾に改行あり）"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"info が dict でない、必須の項目が無い、値が str でない・空"},
#  "補足":["余分な項目は無視する","項目の順は name、base_model、purpose、data_summary、limits"]}
def model_card_md(info):
    # 情報は dict でなければならない
    if not isinstance(info, dict):
        raise ValueError("info は dict である必要があります")
    # 必須の項目が欠けていれば拒否する
    missing = [key for key in _REQUIRED if key not in info]
    if missing:
        raise ValueError(f"必須の項目がありません: {', '.join(missing)}")
    name = _clean_text("name", info["name"])
    lines = [f"# {name}", ""]
    # 項目ごとに見出しを付けて書く
    for key, heading in _SECTIONS:
        text = _clean_text(key, info[key])
        lines.extend([f"## {heading}", "", text, ""])
    return "\n".join(lines)
