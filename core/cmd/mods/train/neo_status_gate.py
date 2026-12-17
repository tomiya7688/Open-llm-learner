# Neo の手法を既定の組み合わせに入れてよいかを、検証状態から判定する純粋な関数。I/O は行わない。標準ライブラリのみ。
# 判断: verified が True の手法だけを既定の組み合わせに入れる。False は既定に入れない（理由文で未検証と分かるようにする）
# 判断: id は空文字を許さず、空なら ValueError にする（どの手法の判定か分からなくなるため）
# 判断: 理由文は手法の id を含めず、判定の結果だけを書く（id の表示は呼び出し側に任せる）

# 判定に必要なキーの一覧。欠けていれば ValueError にする
_REQUIRED_KEYS = ("id", "verified")


# {"責務":{"gate_default":"手法の検証状態から、既定の組み合わせに入れてよいかを判定する"},
#  "処理":["method が辞書か確かめる","必須キー id と verified が揃っているか確かめ、欠けていれば ValueError にする","id が空でない文字列か、verified が bool かを確かめる","verified が True なら許可、False なら不許可の結果と理由を作って返す"],
#  "引数":{"method":"キー id（str）と verified（bool）を持つ辞書"},
#  "戻り値":{"allowed":"既定の組み合わせに入れてよければ True","reason":"判定の理由を書いた日本語の文"},
#  "副作用":"なし（method の辞書は変えない）",
#  "エラー":{"TypeError":"method が辞書でない、id が文字列でない、verified が bool でない時","ValueError":"必須キーが欠けている時、id が空文字の時"},
#  "補足":["verified の値が 1 や 0 など bool 以外なら TypeError にする（真偽の取り違えを防ぐため）"]}
def gate_default(method):
    # 辞書でなければキーを確かめられないので先に止める
    if not isinstance(method, dict):
        raise TypeError("method は辞書で指定してください")

    # 欠けている必須キーを名前ごとにまとめて報告する
    missing = [key for key in _REQUIRED_KEYS if key not in method]
    if missing:
        raise ValueError("method に必須キーがありません: " + ", ".join(missing))

    # id は文字列で、空でないことを確かめる
    method_id = method["id"]
    if not isinstance(method_id, str):
        raise TypeError("id は文字列で指定してください")
    if method_id == "":
        raise ValueError("id は空にできません")

    # verified は bool だけを受け付け、1 や 0 を真偽として扱わない
    verified = method["verified"]
    if not isinstance(verified, bool):
        raise TypeError("verified は bool で指定してください")

    # 検証済みなら既定の組み合わせに入れる
    if verified:
        return {"allowed": True, "reason": "検証済みのため既定の組み合わせに入れられます"}

    # 未検証なら既定の組み合わせに入れず、その理由を返す
    return {"allowed": False, "reason": "未検証のため既定の組み合わせに入れない"}
