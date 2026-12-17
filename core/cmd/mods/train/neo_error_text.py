# Neo のエラーの code を、利用者に分かる日本語の説明文にする純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 説明文は辞書で対応させ、知らない code は ValueError にする（推測で文を作らない）
# 判断: 空の文字列も知らない code として ValueError にする
# 判断: 説明文は 1 行の日本語とし、code の名前はそのまま表に出さない

# 判断: code と説明文の対応。説明文は仕様どおりの文言を使う
_MESSAGES = {
    "composition_empty": "層の並びが空です。",
    "composition_unknown_letter": "層に使えない文字があります（使えるのは M・W・G・S・A です）。",
    "composition_last_not_global": "最後の層は全体注意（G または A）にしてください。",
    "budget_exceeded": "予算を超えています。配置を見直してください。",
    "resume_mismatch": "保存時と組み立てが違うため再開できません。",
    "tier_unknown": "資源の階層が不明です。",
    "method_unverified": "未検証の手法のため既定の組み合わせには入れられません。",
}


# {"責務":{"explain":"エラーの code に対応する日本語の説明文を返す"},
#  "処理":["code が文字列か確かめる","空の文字列と辞書に無い code は ValueError にする","辞書から説明文を取り出して返す"],
#  "引数":{"code":"エラーを表す識別子（例: composition_empty）"},
#  "戻り値":{"message":"利用者に示す日本語の説明文"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"code が文字列でない時","ValueError":"code が空、または対応する説明文が無い時"},
#  "補足":["説明文は _MESSAGES の辞書だけから作る"]}
def explain(code: str) -> str:
    # 型を確かめる
    if not isinstance(code, str):
        raise TypeError("code は文字列で指定してください")

    # 空と未知の code は説明文が無いので ValueError にする
    if code == "" or code not in _MESSAGES:
        raise ValueError("未知の code です: " + repr(code))

    # 対応する説明文を返す
    return _MESSAGES[code]
