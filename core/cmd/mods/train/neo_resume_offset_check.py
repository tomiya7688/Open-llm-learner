# 判断: 範囲外は例外にせず、problems に理由を入れて返す。引数の負の値は仕様外なので ValueError とする。
# {"責務": "再開位置がファイルサイズの範囲内かを判定する", "処理": "再開位置がファイルサイズ以下なら ok とし、超えたら problems に「再開位置が範囲外」を入れる", "引数": {"offset": "再開位置（int 0 以上）", "file_size": "ファイルサイズ（int 0 以上）"}, "戻り値": "{\"ok\": 範囲内なら True, \"problems\": 問題の説明の list}", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "どちらかが負"}}
def neo_resume_offset_check(offset: int, file_size: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(offset, bool) or not isinstance(offset, int):
        raise TypeError("offset は int で指定してください")
    if isinstance(file_size, bool) or not isinstance(file_size, int):
        raise TypeError("file_size は int で指定してください")
    # 値の範囲を確認する
    if offset < 0:
        raise ValueError("offset は 0 以上である必要があります")
    if file_size < 0:
        raise ValueError("file_size は 0 以上である必要があります")
    # ファイルサイズ以下なら ok にする
    problems = [] if offset <= file_size else ["再開位置が範囲外"]
    return {"ok": not problems, "problems": problems}
