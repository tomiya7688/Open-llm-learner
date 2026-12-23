# CSV のヘッダー行に、空の列名と重複した列名が無いかを検査する純粋関数を提供するモジュール。
# 列名の重複は列単位の学習データを壊すため、学習前に検出する目的で使う。
# {"責務":"ヘッダー行（列名の list）を検査し、結果を dict で返す","処理":["空のリストなら問題を 1 件にして終える","各列名を前後の空白を除いて比べる（大文字と小文字は区別する）","空の列名は、1 始まりの列番号つきの問題にする","同じ列名が 2 回以上ある時は、その列名ごとに 1 件の問題にし、全ての列番号を並べる"],"引数":{"モジュール":"外部から読み込まれる時の参照先（副作用なし）"},"戻り値":{"型":"なし","内容":"neo_csv_header_unique_check 関数を提供する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"header が list でない時","ValueError":"header の要素に str 以外がある時"}}


# {"責務":"CSV ヘッダーの列名が空でなく、重複が無いかを検査して結果を返す","処理":["header が list でなければ TypeError にする","header が空なら ok False と『ヘッダーが空です』を返す","各要素が str かを確かめ、str でなければ ValueError にする","前後の空白を除いた列名で空かを確かめ、空なら列番号つきの問題を追加する","空でない列名を出現順に数え、2 回以上の列名は列番号の一覧つきで問題にする"],"引数":{"header":"列名の list。各要素は str でなければならない。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"ok（問題が無ければ True）、columns（列数）、problems（問題文の list）を持つ dict"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"header が list でない時","ValueError":"header の要素に str 以外が含まれる時"}}
def neo_csv_header_unique_check(header: list) -> dict:
    # 引数の型を確かめる（list 以外は受け付けない）
    if not isinstance(header, list):
        raise TypeError("header は list にしてください: %s" % type(header).__name__)

    # 空のヘッダーは列が無いため、問題を 1 件だけ返す
    if len(header) == 0:
        return {"ok": False, "columns": 0, "problems": ["ヘッダーが空です"]}

    problems = []
    # 前後の空白を除いた列名 -> その列の 1 始まりの番号の一覧（出現順を保つ）
    positions = {}
    for index, name in enumerate(header, start=1):
        # 要素が str でなければ、列名として扱えないため ValueError にする
        if not isinstance(name, str):
            raise ValueError("列 %d は str にしてください: %s" % (index, type(name).__name__))
        stripped = name.strip()
        # 空の列名は、重複の検査には入れず、列番号つきの問題として扱う
        if stripped == "":
            problems.append("列 %d: 列名が空です" % index)
            continue
        positions.setdefault(stripped, []).append(index)

    # 2 回以上出た列名は、その列名ごとに 1 件の問題にする（大文字と小文字は別の名前）
    for name, indexes in positions.items():
        if len(indexes) > 1:
            numbers = ", ".join(str(i) for i in indexes)
            problems.append("列名が重複しています: '%s' (列 %s)" % (name, numbers))

    return {"ok": len(problems) == 0, "columns": len(header), "problems": problems}
