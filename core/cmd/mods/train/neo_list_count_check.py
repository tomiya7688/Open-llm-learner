# 判断: 件数は 1 以上 100 以下だけを有効とする。0 件と 101 件以上は problems に入れる。count_text は範囲外でも実際の件数を示すため常に作る。list 以外（tuple を含む）は TypeError とする。
# 件数の下限と上限（両端を含む）
MIN_COUNT = 1
MAX_COUNT = 100


# {"責務": "件数の一覧が扱える範囲かを検査し、表示用の件数を作る", "処理": "list 型を確認し、長さが 1〜100 件かを判定する。件数は範囲外でも「N 件」の形で示す", "引数": {"items": "件数を数える対象（list）。中身の型は問わない"}, "戻り値": "ok、problems、count_text を持つ辞書", "エラー": {"TypeError": "items が list でない（tuple を含む）"}}
def list_count_check(items: list) -> dict:
    # 型を先に確認する。仕様どおり list だけを受け付け、tuple などは拒否する
    if not isinstance(items, list):
        raise TypeError("items は list で指定してください")
    # 中身は見ず、長さだけを数える（要素の型や内容は件数の検査と無関係）
    count = len(items)
    # 件数はどの値でも示す。範囲外の時に件数が分からないと、利用者が何を直せばよいか判断できないため
    count_text = f"{count} 件"
    problems = []
    if not (MIN_COUNT <= count <= MAX_COUNT):
        problems.append(f"件数は {MIN_COUNT} 以上 {MAX_COUNT} 以下で指定してください（実際は {count} 件）")
    return {"ok": not problems, "problems": problems, "count_text": count_text}
