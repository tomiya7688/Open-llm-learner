# チェックポイントの容量見積もり（H03）。保存する世代の数と 1 件の大きさから、必要な容量を返す純粋な関数。
# {"責務":{"module":"世代数と 1 件の大きさから必要な容量（バイトと GB）を見積もる。保存計画 checkpoint_retention.plan_retention と併用する"},
#  "処理":["引数が 0 以上の int（bool を除く）かを検査する","世代数と 1 件の大きさを掛けて合計バイトを出す","合計バイトを 1 GB = 10 の 9 乗バイトで割って GB を出す"],
#  "引数":{"max_count":"保存する世代の数（0 以上の int）","size_bytes":"1 件の大きさ（バイト、0 以上の int）"},
#  "戻り値":{"total_bytes":"必要な合計バイト数（int）","total_gb":"必要な合計 GB（float、10 の 9 乗バイトを 1 GB とする）"},
#  "副作用":{"ファイル":"なし","外部":"なし"},
#  "エラー":"引数が int でない、bool、または負の値の時は ValueError",
#  "補足":["plan_retention の max_count と同じ意味の値をそのまま渡せる","容量の上限の検査は行わない（上限との比較は呼び出し側の責務）"]}

# 1 GB をバイトで表す（10 の 9 乗。GiB ではない）
BYTES_PER_GB = 10**9


# {"責務":{"_check_non_negative_int":"引数が 0 以上の int（bool を除く）であることを検査する"},
#  "処理":["bool は int の部類だが、件数・容量としては受け付けない","int でないか負の値なら ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"検査する値"},
#  "戻り値":{},
#  "副作用":{"ファイル":"なし"},
#  "エラー":"bool・int 以外・負の値は ValueError"}
def _check_non_negative_int(name, value):
    # bool は int のサブクラスなので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は 0 以上の int で指定してください。")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください。")


# {"責務":{"estimate_budget":"保存する世代の数と 1 件の大きさから、必要な容量（バイトと GB）を見積もる"},
#  "処理":["max_count と size_bytes を検査する","合計バイト = max_count × size_bytes を求める","合計バイトを GB に換算する（10 の 9 乗で割る）"],
#  "引数":{"max_count":"保存する世代の数（0 以上の int）","size_bytes":"1 件の大きさ（バイト、0 以上の int）"},
#  "戻り値":{"total_bytes":"必要な合計バイト数（int）","total_gb":"必要な合計 GB（float）"},
#  "副作用":{"ファイル":"なし","外部":"なし"},
#  "エラー":"引数が 0 以上の int でない時は ValueError",
#  "補足":["max_count が 0 の時は合計 0 を返す（保存しない設定）","純粋な関数で、同じ入力には同じ結果を返す"]}
def estimate_budget(max_count, size_bytes):
    _check_non_negative_int("max_count", max_count)
    _check_non_negative_int("size_bytes", size_bytes)
    # 整数のまま掛けるので、大きな値でも桁あふれしない
    total_bytes = max_count * size_bytes
    return {"total_bytes": total_bytes, "total_gb": total_bytes / BYTES_PER_GB}
