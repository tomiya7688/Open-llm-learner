# 判断: 先頭の一致だけを見る。大文字小文字は区別せず、"http://" と "https://" 以外は拒否する。str 以外は TypeError とする。


# {"責務": "URL の先頭が http か https かを検査する", "処理": "小文字に変換した URL が http:// か https:// で始まるかを確かめ、結果を ok と problems の形で返す", "引数": {"url": "検査する URL の文字列"}, "戻り値": "ok と problems を持つ dict。問題が無ければ ok が True で problems は空", "エラー": {"TypeError": "url が str でない（bool を含む）"}}
def check_url_scheme(url: str) -> dict:
    # 型を先に確認する（bool は str ではないが念のため明示する）
    if isinstance(url, bool) or not isinstance(url, str):
        raise TypeError("url は str で指定してください")
    # 大文字小文字を区別せず先頭を見る
    lowered = url.lower()
    if lowered.startswith("http://") or lowered.startswith("https://"):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["http か https のみ"]}
