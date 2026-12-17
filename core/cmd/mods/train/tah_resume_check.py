# TAH の学習を再開する時に、保存した設定と現在の設定が一致するかを確かめる純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 比べる項目は pattern・heads・head_dim・n_layers の 4 つだけとし、値は == で比べる（pattern は空白を含むそのままの文字列で比べる）
# 判断: キーが欠けている時は TypeError ではなく ok=False と理由で返す（設計の指定どおり）
# 判断: 理由の文では、違う項目を上の並び順（pattern, heads, head_dim, n_layers）で列挙する

# 比べる設定のキー（この順に理由へ並べる）
_KEYS = ("pattern", "heads", "head_dim", "n_layers")


# {"責務":{"_missing_keys":"設定の辞書に無い比較キーを一覧にする"},
#  "引数":{"config":"TAH の設定の辞書"},
#  "戻り値":"無いキーの一覧（順序は _KEYS どおり。無ければ空の一覧）",
#  "副作用":"なし"}
def _missing_keys(config):
    return [key for key in _KEYS if key not in config]


# {"責務":{"check_resume":"保存した設定と現在の設定を比べ、学習を再開してよいか返す"},
#  "処理":["saved と current が辞書か確かめる","それぞれに比較キーが揃っているか確かめ、欠けていれば ok=False と理由を返す","各キーの値を比べ、違うものを理由に並べる","違いが無ければ ok=True と空の理由を返す"],
#  "引数":{"saved":"保存時の TAH 設定の辞書（キー: pattern・heads・head_dim・n_layers）","current":"現在の TAH 設定の辞書（同じキー）"},
#  "戻り値":{"ok":"再開してよければ True","reason":"違う項目や欠けたキーの理由（日本語）。一致なら空文字"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"saved または current が辞書でない時"}}
def check_resume(saved, current):
    if not isinstance(saved, dict):
        raise TypeError("saved は辞書で指定してください")
    if not isinstance(current, dict):
        raise TypeError("current は辞書で指定してください")

    missing_saved = _missing_keys(saved)
    if missing_saved:
        return {"ok": False, "reason": "保存時の設定にキーがありません: " + "、".join(missing_saved)}
    missing_current = _missing_keys(current)
    if missing_current:
        return {"ok": False, "reason": "現在の設定にキーがありません: " + "、".join(missing_current)}

    # 値が違う項目を、保存時と現在の値を添えて並べる
    diffs = []
    for key in _KEYS:
        if saved[key] != current[key]:
            diffs.append(key + "（保存時 " + str(saved[key]) + "、現在 " + str(current[key]) + "）")
    if not diffs:
        return {"ok": True, "reason": ""}
    return {"ok": False, "reason": "設定が保存時と違うため再開できません: " + "、".join(diffs)}
