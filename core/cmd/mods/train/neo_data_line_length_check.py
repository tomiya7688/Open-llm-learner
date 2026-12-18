# 判断: 純粋関数。副作用なし。
# 1 行の文字数が上限以下か検査する（U9343）。
# 外部への通信・時刻の取得・保存は行わない。


# {"責務":"1 行の文字数が上限以下か検査する","処理":["length と limit が int（bool を除く）かを確かめる","length が負、または limit が 1 未満なら ValueError にする","length が limit を超えたら problems に入れる"],"引数":{"length":"1 行の文字数（int、0 以上）","limit":"上限の文字数（int、1 以上）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"int でない時（bool を含む）は TypeError、length が 0 未満または limit が 1 未満の時は ValueError"}
def neo_data_line_length_check(length, limit):
    # bool は int の一種だが、文字数としては扱わず拒否する
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("文字数は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("上限は int で指定してください")
    if length < 0:
        raise ValueError("文字数は 0 以上で指定してください")
    if limit < 1:
        raise ValueError("上限は 1 以上で指定してください")
    problems = []
    # 上限を超えた行は問題として記録する
    if length > limit:
        problems.append("1 行の文字数が上限を超えています")
    return {"ok": not problems, "problems": problems}
