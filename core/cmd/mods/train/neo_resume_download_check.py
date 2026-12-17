# 判断: 総バイト数が 1 未満は呼び出しの誤りとして ValueError にし、取得位置の外れだけを {ok, problems} で返す。型違い（bool を含む）は TypeError とする。


# {"責務": "途中まで取得したバイト数が再開できる範囲にあるかを確かめる", "処理": "fetched が 0 以上 total 以下なら ok とし、外れていれば取得位置の問題を返す", "引数": {"fetched": "途中までの取得バイト数の int", "total": "総バイト数の int。1 以上"}, "戻り値": "範囲内なら {ok: true, problems: []}、外れていれば {ok: false, problems: [\"取得位置が範囲外\"]}", "エラー": {"TypeError": "fetched または total が int でない（bool を含む）", "ValueError": "total が 1 未満"}}
def neo_resume_download_check(fetched: int, total: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(fetched, bool) or not isinstance(fetched, int):
        raise TypeError("fetched は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 総数の誤りは呼び出し側の問題なので拒否する
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    # 取得位置が 0 以上 total 以下なら再開できる
    if 0 <= fetched <= total:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["取得位置が範囲外"]}
