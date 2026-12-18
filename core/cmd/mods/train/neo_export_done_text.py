# 判断: 名前は str のみ受け付ける。空文字とスラッシュを含む名前は表示用として不正なので ValueError とする。
# {"責務": "書き出し完了の表示文を作る", "処理": "名前が空でなく、スラッシュを含まないことを確認してから「書き出し完了: 名前」にする", "引数": {"name": "ファイル名（str、空でなく、スラッシュを含まない）"}, "戻り値": "「書き出し完了: 名前」の文字列", "エラー": {"TypeError": "name が str でない", "ValueError": "name が空、またはスラッシュを含む"}}
def neo_export_done_text(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空とスラッシュを確認する
    if name == "":
        raise ValueError("name は空にできません")
    if "/" in name:
        raise ValueError("name にスラッシュを含めることはできません")
    return f"書き出し完了: {name}"
