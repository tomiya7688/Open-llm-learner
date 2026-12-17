# 判断: 段階は str のみ受け付け（非 str は TypeError）。大文字・前後空白・空文字も登録外として ValueError にする。
# 段階コードは内部の固定値なので、表記ゆれを黙って直さず呼び出し側の誤りとして知らせる。

# 段階コードと表示文字列の対応表
# 理由: 変換を辞書で一箇所にまとめ、表示の追加や変更を一行で済むようにする
_STAGE_TEXT = {
    "none": "抑制なし",
    "light": "軽い抑制",
    "heavy": "強い抑制",
}

# 受け付ける段階コードの一覧（エラー文に載せる）
# 理由: 使える値を利用者に示し、次の呼び出しで直せるようにする
_ALLOWED_TEXT = ", ".join(_STAGE_TEXT)


# {"責務": "抑制の段階コードを表示用の日本語にする", "処理": "型を確認し、対応表で段階を引く。登録のない値は ValueError にする", "引数": {"stage": "抑制の段階。none、light、heavy のいずれかの str"}, "戻り値": "表示用の日本語。抑制なし、軽い抑制、強い抑制のいずれか", "エラー": {"TypeError": "stage が str でない", "ValueError": "登録のない段階の文字列（空文字や大文字を含む）"}}
def throttle_text(stage: str) -> str:
    # 型を先に確認する。None や数値を文字列として扱うと、意図しない一致や別の例外になるため
    if not isinstance(stage, str):
        raise TypeError("stage は str で指定してください")
    # 大文字化や空白の除去はしない。段階は固定の値なので、別の表記は受け付けない方が安全
    if stage not in _STAGE_TEXT:
        raise ValueError(f"未知の抑制段階です: {stage!r}（指定可能: {_ALLOWED_TEXT}）")
    # 登録済みの段階だけ表示文字列を返す
    return _STAGE_TEXT[stage]
