"""プロンプトの雛形に値を埋め込む純粋関数を提供する。

設計書 docs/design/user-utilities-18.md の R20 節に従う。
"""

# {"責務": "{name} 形式の欄を値で置き換え、欠けた欄があれば止める", "処理": "テンプレートを先頭から1回だけ走査し、{{ と }} は波括弧1個に変換、{name} は values[name] に置換する。置換した値の中の波括弧は再展開しない", "引数": "template は str の雛形、values は str から str への dict", "戻り値": "置換済みの str", "エラー": "欄に対応する値が無ければ KeyError、template が str でなければ TypeError、values が dict でない・キーか値が str でなければ TypeError、閉じていない { や対応しない } は ValueError", "補足": "値は再帰的に展開しない。副作用は無く、引数を変更しない"}
def render_prompt_template(template: str, values: dict[str, str]) -> str:
    # 型の検査: 雛形は str、値は str→str の dict であること
    if not isinstance(template, str):
        raise TypeError("template は str である必要があります")
    if not isinstance(values, dict):
        raise TypeError("values は dict である必要があります")
    for key, value in values.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise TypeError("values のキーと値は str である必要があります")

    # 出力を組み立てる部品の列
    parts: list[str] = []
    i = 0
    n = len(template)
    while i < n:
        ch = template[i]
        if ch == "{":
            # 「{{」は波括弧1個として出力する
            if i + 1 < n and template[i + 1] == "{":
                parts.append("{")
                i += 2
                continue
            # 閉じ括弧「}」を探して欄名を取り出す
            end = template.find("}", i + 1)
            if end == -1:
                raise ValueError("閉じていない { があります")
            # 欄名に { が含まれる場合は雛形の書き方が不正
            name = template[i + 1:end]
            if "{" in name:
                raise ValueError("欄名の中に { は使えません")
            # 欄に対応する値が無ければ止める
            if name not in values:
                raise KeyError(name)
            parts.append(values[name])
            i = end + 1
        elif ch == "}":
            # 「}}」は波括弧1個として出力する。単独の } は不正
            if i + 1 < n and template[i + 1] == "}":
                parts.append("}")
                i += 2
                continue
            raise ValueError("対応しない } があります")
        else:
            # 通常の文字はそのまま出力する
            parts.append(ch)
            i += 1
    return "".join(parts)
