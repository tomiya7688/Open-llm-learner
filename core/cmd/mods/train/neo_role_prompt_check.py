# 判断: 空・改行・長さ超過を problems に分けて返す。型違いと上限の範囲外は例外にする（bool は int として扱わない）。
# {"責務": "役割の指示文が使える形かを確かめる", "処理": "空でないこと、改行を含まないこと、長さが上限以下であることを順に確かめ、問題を problems に集める", "引数": {"text": "役割の指示文（str）", "max_len": "長さの上限（int、1 以上）"}, "戻り値": "{\"ok\": 問題が無ければ True, \"problems\": 問題の一覧（日本語の文字列）}", "エラー": {"TypeError": "text が str でない、または max_len が int でない（bool を含む）", "ValueError": "max_len が 1 未満"}}
def neo_role_prompt_check(text: str, max_len: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise TypeError("max_len は int で指定してください")
    # 上限の範囲を確認する
    if max_len < 1:
        raise ValueError("max_len は 1 以上である必要があります")
    # 問題を順に集める
    problems = []
    if text == "":
        problems.append("空")
    if "\n" in text or "\r" in text:
        problems.append("改行")
    if len(text) > max_len:
        problems.append("長さの上限")
    return {"ok": not problems, "problems": problems}
