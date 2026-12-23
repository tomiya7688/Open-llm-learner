"""保護者の同意の記録（consent.record_consent）を、パラメータ辞書から呼び出す薄い配線モジュール（U2008）。

役割の語・範囲・日時の検査は consent に任せ、ここでは入力の形（dict・キーの有無・型）の検査と呼び出しだけを行う。
記録は辞書で返すだけで、保存はしない（個人情報を保存しない設計）。標準ライブラリと consent のみに依存する。
"""

from consent import record_consent


# 配線された処理の識別名。
OP_NAME = "utility_consent_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("guardian", "scope", "at")


# {"責務":"パラメータ辞書を受け取り、record_consent の記録を record キーに入れて返す",
#  "処理":["params が dict か確認する","必須キー（guardian・scope・at）の有無を検査する","各値が文字列かを確かめる","record_consent を params の値で呼ぶ","結果を {\"record\": 結果} で返す"],
#  "引数":{"params":"dict。キー guardian（役割の語。例: 保護者）、scope（範囲の名前）、at（ISO 8601 の日時・秒まで）を含む"},
#  "戻り値":"{\"record\": {guardian, scope, at} の dict} の dict",
#  "副作用":"なし。記録は保存せず、params を変更しない",
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"必須キーが無い・文字列でない場合。役割の語や日時の不正は record_consent の ValueError をそのまま伝える"}}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # 各値の型を確かめる。中身の検査は record_consent に任せる。
    for key in _REQUIRED_KEYS:
        if not isinstance(params[key], str):
            raise ValueError(f"{key} は文字列で指定してください")

    # 値をそのまま渡し、記録を record に入れて返す。params 自体は書き換えない。
    return {"record": record_consent(params["guardian"], params["scope"], params["at"])}
