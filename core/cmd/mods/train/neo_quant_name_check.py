# 判断: 量子化名は大文字小文字と前後の空白を含めて完全一致のみ有効とする。空文字は未指定として problems に入れる。str 以外は型違いとして TypeError にする。
# 許可する量子化名の一覧（案内文もこの順で並べる）
ALLOWED_QUANT_NAMES = ("Q4_K_M", "Q5_K_M", "Q8_0", "F16", "F32")


# {"責務": "量子化名が許可された名前のいずれかかを検査する", "処理": "str 型を確認したうえで空文字と許可一覧との完全一致を調べ、外れた理由を problems に入れる", "引数": {"name": "検査する量子化名（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list} の辞書。ok が True の時 problems は空のリスト", "エラー": {"TypeError": "name が str でない場合（bool や数値、None を含む）"}}
def check_quant_name(name: str) -> dict:
    # 型を先に確認する（数値や None を文字列として比べると誤判定になるため）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    problems = []
    # 空文字は「指定がない」ことなので、一覧の照合より前に理由を出す
    if name == "":
        problems.append("量子化名が空です")
    # 完全一致だけを許可する。小文字化や空白の除去で補正すると、
    # 後段の処理が求める正確な表記と食い違うため、補正は行わない
    elif name not in ALLOWED_QUANT_NAMES:
        allowed = "、".join(ALLOWED_QUANT_NAMES)
        problems.append(f"未対応の量子化名です: {name}（許可: {allowed}）")
    # 問題が無いかどうかを ok に、理由の一覧を problems にまとめて返す
    # 例外にしないのは、呼び出し側が理由を画面に並べて示せるようにするため
    return {"ok": not problems, "problems": problems}
