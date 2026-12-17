# 判断: 真偽値の表示は「有効」「無効」の2語のみとし、真偽値以外の値（0・1 などの整数を含む）は数値扱いせず拒否する。
# {"責務": "真偽値を有効・無効の表示語に変換する", "処理": "引数が bool であることを確かめ、真なら有効、偽なら無効を返す", "引数": {"flag": "真偽値（bool のみ）"}, "戻り値": "有効 または 無効 の文字列", "エラー": "flag が bool でない場合は TypeError（整数の 0 や 1 も含む）"}


def enabled_word(flag: bool) -> str:
    # bool は int の部分型なので、isinstance(flag, int) では判定しない
    if not isinstance(flag, bool):
        raise TypeError("flag は bool である必要があります")

    return "有効" if flag else "無効"
