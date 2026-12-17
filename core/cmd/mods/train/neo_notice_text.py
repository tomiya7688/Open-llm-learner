# 判断: 仕様に無い info・error の表示名は「情報」「エラー」とし、表示は 表示名(レベル): 文面 の形に統一する。文面の前後の空白は削らない。
# {"責務": "注意の1行文字列を レベル表示名(レベル): 文面 の形で作る", "処理": "レベルを許可値と照合し、対応する表示名と文面を結合する", "引数": {"level": "info・warn・error のいずれか", "text": "通知の文面（空でないこと）"}, "戻り値": "表示名(レベル): 文面 の文字列", "エラー": "level または text が str でない場合は TypeError、level が許可値以外・text が空（空白のみを含む）の場合は ValueError"}

# レベルごとの表示名。キーは許可するレベルそのもの
_LEVEL_LABELS = {
    "info": "情報",
    "warn": "注意",
    "error": "エラー",
}


def notice_line(level: str, text: str) -> str:
    # 型の検査を先に行う
    if not isinstance(level, str):
        raise TypeError("level は str である必要があります")
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")

    # レベルは許可値のいずれかのみ受け付ける。大文字などの揺れは拒否する
    if level not in _LEVEL_LABELS:
        raise ValueError("level は info・warn・error のいずれかである必要があります")
    if text.strip() == "":
        raise ValueError("text は空にできません")

    return f"{_LEVEL_LABELS[level]}({level}): {text}"
