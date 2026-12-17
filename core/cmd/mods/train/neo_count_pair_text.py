# 判断: 成功・失敗の件数は0以上の整数のみ受け付け、0 件は「成功 0・失敗 0」のように通常どおり表示する。
# {"責務": "成功件数と失敗件数を「成功 N・失敗 M」の1行で表示する", "処理": "両件数の型と範囲を検査し、成功と失敗を中黒で区切って結合する", "引数": {"ok": "成功件数（0以上の整数、bool は不可）", "ng": "失敗件数（0以上の整数、bool は不可）"}, "戻り値": "成功 N・失敗 M の文字列", "エラー": "ok または ng が int でない場合（bool を含む）は TypeError、負の値の場合は ValueError"}


def count_pair_line(ok: int, ng: int) -> str:
    # 型の検査。bool は int の部分型なので個別に除外する
    if isinstance(ok, bool) or not isinstance(ok, int):
        raise TypeError("ok は int である必要があります")
    if isinstance(ng, bool) or not isinstance(ng, int):
        raise TypeError("ng は int である必要があります")

    # 件数は0以上のみ受け付ける
    if ok < 0:
        raise ValueError("ok は0以上である必要があります")
    if ng < 0:
        raise ValueError("ng は0以上である必要があります")

    return f"成功 {ok}・失敗 {ng}"
