# 判断: 引数を取らないため入力の扱いは無い。符号は固定順で返し、呼び出しごとに新しい list を返すので、受け取った側で変更しても内部の一覧は変わらない。
"""既知の問題の符号の一覧を返すモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

# 既知の問題の符号（固定順）
_KNOWN_ERROR_CODES = ("layer_rule", "tier_mismatch", "signature_mismatch", "resource_over")


# {"責務": "既知の問題の符号の一覧を固定順で返す", "処理": "内部の固定の並びから新しい list を作って返す", "引数": "無し", "戻り値": "[\"layer_rule\", \"tier_mismatch\", \"signature_mismatch\", \"resource_over\"] の順の list", "エラー": "引数を渡された場合は Python の仕様により TypeError", "補足": "返された list を書き換えても次の呼び出しの結果は変わらない"}
def known_error_codes() -> list:
    # 内部の tuple から毎回新しい list を作り、呼び出し元の書き換えの影響を避ける
    return list(_KNOWN_ERROR_CODES)
