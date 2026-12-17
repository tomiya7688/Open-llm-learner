# 判断: シャード数は 1〜10000 の int を有効とする。範囲外は例外にせず problems に理由を入れて返す。bool と int 以外は型違いとして TypeError にする。
# シャード数の下限と上限。0 シャードは保存先が無く、上限は管理しきれる件数の目安
MIN_SHARD_COUNT = 1
MAX_SHARD_COUNT = 10000


# {"責務": "シャード数が 1〜10000 の範囲にあるかを検査する", "処理": "int かどうかを確認し、範囲外なら理由を problems に入れる。問題が無い時は ok を True にする", "引数": {"shard_count": "シャード数。int（bool 不可）"}, "戻り値": "{ok: bool, problems: list of str} の辞書", "エラー": {"TypeError": "shard_count が int でない、または bool"}}
def shard_count_check(shard_count: int) -> dict:
    # 型を先に確認する。True を 1 として通すと、誤った入力が検査を素通りするため拒否する
    if isinstance(shard_count, bool) or not isinstance(shard_count, int):
        raise TypeError("shard_count は int で指定してください")
    # 範囲外は例外にせず problems として返す。呼び出し側が複数の検査結果をまとめて表示できるようにするため
    problems = []
    if shard_count < MIN_SHARD_COUNT:
        problems.append(f"シャード数は {MIN_SHARD_COUNT} 以上である必要があります")
    elif shard_count > MAX_SHARD_COUNT:
        problems.append(f"シャード数は {MAX_SHARD_COUNT} 以下である必要があります")
    # 問題が 1 つも無い時だけ ok にする
    return {"ok": not problems, "problems": problems}
