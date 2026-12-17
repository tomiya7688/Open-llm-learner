# 判断: 行数は 0 以上の int のみ受け付ける。bool は数値として扱わず TypeError、負の値は ValueError とする。未指定の既定値は設けない（引数は必須）。
# {"責務": "行数を「12 行」の形の表示用文字列にする", "処理": "型を確認してから範囲を確認し、数値と「 行」を連結する", "引数": {"line_count": "行数。0 以上の int（bool 不可）"}, "戻り値": "「12 行」の形の文字列", "エラー": {"TypeError": "line_count が int でない（bool を含む）", "ValueError": "line_count が負"}}
def line_count_text(line_count: int) -> str:
    # bool は int のサブクラスなので、型の検査で明示的に除外する（True を 1 行として扱わないため）
    if isinstance(line_count, bool) or not isinstance(line_count, int):
        raise TypeError("line_count は int で指定してください")
    # 行数は数えた結果なので、負の値には意味がない。黙って 0 にせず例外で知らせる
    if line_count < 0:
        raise ValueError("line_count は 0 以上である必要があります")
    # 数字と単位の間には半角スペースを入れ、他の表示と形を揃える
    # 0 行も「0 行」と表示する（空ファイルを空欄にせず、件数として明示するため）
    return f"{line_count} 行"
