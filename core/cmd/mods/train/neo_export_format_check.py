# 判断: 書き出し形式は大文字・小文字を区別し、前後の空白も含めて完全一致で判定する。空文字や未対応の形式は problems に入れて ok を False にする。
# 対応している書き出し形式の一覧。表示にもこの順番をそのまま使う
ALLOWED_FORMATS = ("gguf", "safetensors", "json")


# {"責務": "書き出し形式が対応する形式かを検査する", "処理": "型を確認し、対応一覧と完全一致するかを判定して、外れていれば対応形式の一覧を添えた問題文を作る", "引数": {"fmt": "検査する書き出し形式の文字列"}, "戻り値": "ok（問題なしなら True）と problems（問題の日本語文のリスト）を持つ dict", "エラー": {"TypeError": "fmt が str でない"}}
def check_export_format(fmt: str) -> dict:
    # 型違いは値の検査ではなく呼び出し側の誤りなので、例外で知らせる
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")

    problems = []
    # 大文字や前後の空白を許すと、ファイル名や設定の食い違いの原因になるため、正規化せず完全一致にする
    if fmt not in ALLOWED_FORMATS:
        # 利用者が次に何を入れればよいか分かるように、対応形式を並べて示す
        choices = ", ".join(ALLOWED_FORMATS)
        problems.append(f"書き出し形式は {choices} のいずれかにしてください")

    # ok は problems が空かどうかだけで決め、二つの値がずれないようにする
    return {"ok": not problems, "problems": problems}
