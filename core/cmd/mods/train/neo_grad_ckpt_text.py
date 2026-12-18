# 判断: 勾配チェックポイントの有無は bool のみを受け付け、文字列や数値（1 や 0 を含む）は型違いとして TypeError にする。
# 判断: bool は int の部分型なので、型確認は bool を先に通す形にする必要はなく、isinstance(enabled, bool) だけで判定する。


# {"責務": "勾配チェックポイントの有無を日本語の表示にする", "処理": "enabled が True なら「勾配チェックポイント 有効」、False なら「勾配チェックポイント 無効」を返す", "引数": {"enabled": "勾配チェックポイントを使うかの bool"}, "戻り値": "表示用の日本語文字列", "エラー": {"TypeError": "enabled が bool でない（1 や 0 を含む）"}}
def neo_grad_ckpt_text(enabled: bool) -> str:
    # 型を先に確認する（1 や 0 は bool として扱わない）
    if not isinstance(enabled, bool):
        raise TypeError("enabled は bool で指定してください")
    if enabled:
        return "勾配チェックポイント 有効"
    return "勾配チェックポイント 無効"
