# 判断: 改行コードの CR と LF が並んだ CRLF の有無だけを見る。単独の CR や単独の LF は問題にしない。


# {"責務": "文字列に CRLF の改行コードが含まれるかを調べる", "処理": "str を検査し、CR の直後に LF が続く並びがあれば問題を 1 件付け、なければ問題なしを返す", "引数": {"text": "調べる文字列"}, "戻り値": "ok と problems を持つ dict", "エラー": {"TypeError": "text が str でない"}}
def crlf_check(text: str) -> dict:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # CR の直後に LF が続く並びを探す
    if "\r\n" in text:
        return {"ok": False, "problems": ["CRLF を含む"]}
    return {"ok": True, "problems": []}
