# 判断: 純粋関数。副作用なし。
# コピーの形式（plain・markdown・code）を表示名に変えるモジュール（U9221）。外部への通信・I/O は行わない。

_LABELS = {"plain": "プレーンテキスト", "markdown": "Markdown", "code": "コード"}


# {"責務":"コピーの形式の文字列を画面に出す表示名に変える","処理":"形式の型を確かめ、表示名の表から値を引く","引数":"fmt: str。plain・markdown・code のいずれか","戻り値":"表示名（str）","エラー":"fmt が str 以外なら TypeError。表に無い値（大文字や他の形式を含む）なら ValueError","補足":"完全一致だけを見る。大文字小文字は区別する"}
def copy_format_label(fmt):
    # 型が str でなければ拒否する。bool や None もここで弾く。
    if not isinstance(fmt, str):
        raise TypeError("fmt は str にしてください")
    # 表に無い形式は拒否する。
    if fmt not in _LABELS:
        raise ValueError("fmt は plain・markdown・code のいずれかにしてください")
    return _LABELS[fmt]
