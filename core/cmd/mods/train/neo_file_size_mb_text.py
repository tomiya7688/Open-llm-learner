# 判断: バイト数は int のみ受け付け、bool は TypeError とする。換算は 1024 進で行い、表示は小数第1位の MB とする。負は ValueError とする。


# {"責務": "ファイルのバイト数を MB 表示の文字列にする", "処理": "バイト数を 1024 で二回割って MB にし、小数第1位まで表示して「3.5 MB」の形で返す", "引数": {"size_bytes": "ファイルのバイト数。0 以上の int（bool 不可）"}, "戻り値": "表示用の文字列（例: 3.5 MB）", "エラー": {"TypeError": "size_bytes が int でない（bool を含む）", "ValueError": "size_bytes が負"}}
def file_size_mb_text(size_bytes: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    # 負のサイズは表示できないので拒否する
    if size_bytes < 0:
        raise ValueError("size_bytes は 0 以上である必要があります")
    # 1024 進で MB に換算し、小数第1位で表示する
    mb = size_bytes / (1024 * 1024)
    return f"{mb:.1f} MB"
