# 判断: 純粋関数。副作用なし。
# コピーの形式（str）が plain・markdown・code かを検査するモジュール（U9222）。外部への通信・I/O は行わない。

_ALLOWED = ("plain", "markdown", "code")


# {"責務":"コピーの形式の文字列が許される値かを検査する","処理":"形式の型を確かめ、許される値の一覧と照合して結果を辞書で返す","引数":"fmt: str。検査する形式","戻り値":"{ok: bool, problems: [str]}。許される値なら ok が true で problems は空","エラー":"fmt が str 以外なら TypeError。許されない値は例外にせず problems に入れる","補足":"完全一致だけを見る。大文字小文字は区別する"}
def copy_format_check(fmt):
    # 型が str でなければ拒否する。bool や None もここで弾く。
    if not isinstance(fmt, str):
        raise TypeError("fmt は str にしてください")
    # 許される値なら問題なし。それ以外は問題として記録する。
    if fmt in _ALLOWED:
        return {"ok": True, "problems": []}
    return {
        "ok": False,
        "problems": ["fmt は plain・markdown・code のいずれかにしてください"],
    }
