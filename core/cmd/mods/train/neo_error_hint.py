# 判断: 符号は neo_error_codes.known_error_codes() にあるものだけを受け付け、それ以外は ValueError とする。空文字や大文字違いも未知として扱う。
"""既知の問題の符号から、直し方の一行の案内を返すモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

from neo_error_codes import known_error_codes

# 符号ごとの直し方の案内（各符号で文が異なる）
_HINTS = {
    "layer_rule": "層の依存方向の規則に反しています。上位の層から下位の層へだけ依存するよう呼び出しを直してください。",
    "tier_mismatch": "階層の種類が一致していません。接続する両方の階層を揃えてから繋いでください。",
    "signature_mismatch": "関数の引数や戻り値の形が合っていません。呼び出し側と定義側の署名を揃えてください。",
    "resource_over": "資源の上限を超えています。入力を小さくするか、上限の設定を見直してください。",
}


# {"責務": "既知の符号に対応する直し方の一行の案内を返す", "処理": "符号の型を検査し、既知の一覧にあれば対応する案内の文を返す", "引数": "code: 問題の符号の文字列", "戻り値": "直し方の案内の文の str", "エラー": "code が str でない場合は TypeError、既知の一覧にない符号は ValueError", "補足": "既知の符号は neo_error_codes.known_error_codes() の 4 件に限る"}
def error_hint(code: str) -> str:
    # 型違いは未知の符号と区別して TypeError にする
    if not isinstance(code, str):
        raise TypeError("code は str で指定してください")
    # 既知の一覧にない符号は案内を作れないので拒否する
    if code not in known_error_codes():
        raise ValueError("未知の符号です: " + code)
    return _HINTS[code]
