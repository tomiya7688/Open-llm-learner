# 計画の辞書から、キーの順序に依らない SHA-256 の 16 進文字列を作る純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 辞書以外は TypeError にする。JSON にできない値は json の TypeError をそのまま送出し、キーの順序だけを正規化して同じ内容の計画は同じ値にする

from __future__ import annotations

import hashlib
import json


# {"責務":{"plan_fingerprint":"計画の辞書から、キーの順序に依らない SHA-256 の 16 進文字列を作る"},
#  "処理":["plan が dict か確かめ、違えば TypeError にする","sort_keys=True・区切り文字なし・ensure_ascii=False で JSON 文字列にする","JSON 文字列を UTF-8 にしてから SHA-256 を計算する","16 進文字列（64 文字）を返す"],
#  "引数":{"plan":"計画の辞書（JSON にできる値だけを含む）"},
#  "戻り値":{"fingerprint":"SHA-256 の 16 進文字列（64 文字）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"plan が dict でない時、または JSON にできない値を含む時（json の TypeError をそのまま送出）"},
#  "補足":["ネストした辞書もキー順に正規化されるため、入れ子の順序も結果に影響しない"]}
def plan_fingerprint(plan: dict) -> str:
    # 型を確かめる
    if not isinstance(plan, dict):
        raise TypeError("plan は dict で指定してください")

    # キー順を揃え、空白のない JSON 文字列にする（日本語はそのまま残す）
    text = json.dumps(plan, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    # UTF-8 のバイト列にして SHA-256 を計算し、16 進文字列で返す
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
