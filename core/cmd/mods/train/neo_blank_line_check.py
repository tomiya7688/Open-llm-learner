# 判断: 空行は空白（半角・全角・タブ等）だけを含む行とする。空リストは blank 0・ratio_text「0%」・ok True。ok は空行が 0 件の時 True。lines が list でない時と要素が str 以外の時は TypeError とする。
# {"責務": "行のリストから空行の数と割合を求める", "処理": "型を検査し、strip 後に空の行を数えて、件数の割合を整数の百分率に四捨五入する", "引数": {"lines": "行の list。各要素は str"}, "戻り値": "{\"ok\", \"blank\", \"ratio_text\"} を持つ dict。ratio_text は「25%」の形", "エラー": {"TypeError": "lines が list でない、または要素に str 以外が含まれる"}}
def blank_line_check(lines: list[str]) -> dict:
    # 外側の型を先に確認する（tuple などを黙って受け付けないため）
    if not isinstance(lines, list):
        raise TypeError("lines は list で指定してください")
    # 要素を一つずつ確認し、どの位置が違うかを示す
    for index, line in enumerate(lines):
        if not isinstance(line, str):
            raise TypeError(f"lines[{index}] は str で指定してください")
    total = len(lines)
    # strip() は全角空白やタブも取り除くので、見た目だけ空の行も空行として数える
    blank = sum(1 for line in lines if line.strip() == "")
    # 空リストは割合が定義できないため、0% として扱い、0 除算を避ける
    if total == 0:
        return {"ok": True, "blank": 0, "ratio_text": "0%"}
    # 浮動小数点の誤差を避けるため、整数だけで四捨五入する（.5 は切り上げ）
    # 百分率は 100 * blank / total を四捨五入したものなので、2 倍して分子に足して割る
    percent = (200 * blank + total) // (2 * total)
    # ok は空行が無いことを表す。空行の有無は判定結果であり、例外にはしない
    return {"ok": blank == 0, "blank": blank, "ratio_text": f"{percent}%"}
