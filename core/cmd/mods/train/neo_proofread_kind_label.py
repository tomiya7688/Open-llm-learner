# 判断: 純粋関数。副作用なし。
# 指摘の種類を表示名に変える（U9069）。通信・保存は行わない。

_KIND_LABELS = {"spelling": "誤字", "grammar": "文法", "style": "文体"}


# {"責務":"指摘の種類（spelling・grammar・style）を表示名（誤字・文法・文体）に変換する","処理":"引数が文字列か確かめ、対応表から表示名を引く。対応表に無い種類は拒否する","引数":"kind: 指摘の種類の文字列（spelling・grammar・style のいずれか）","戻り値":"表示名の文字列","エラー":"文字列でない時は TypeError。spelling・grammar・style 以外は ValueError","補足":"bool は文字列ではないため TypeError になる"}
def neo_proofread_kind_label(kind):
    # 文字列以外（bool を含む）は推測せずに拒否する
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 対応表に無い種類は表示名を作れないので拒否する
    if kind not in _KIND_LABELS:
        raise ValueError("kind は spelling・grammar・style のいずれかで指定してください")
    return _KIND_LABELS[kind]
