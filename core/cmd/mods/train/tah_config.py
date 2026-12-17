# TAH の設定辞書を検査する純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 必須キーは n_layers・pattern・heads・head_dim・context の 5 つとし、それ以外のキーは無視する
# 判断: 不正な型や範囲外は例外にせず、problems に日本語の理由を入れて返す
# 判断: bool は整数として扱わない（True を 1 としない）
# 判断: context の上限は設けない（1 以上の整数であれば受け付ける）

from tah_layer_pattern import parse_pattern

_REQUIRED = ("n_layers", "pattern", "heads", "head_dim", "context")


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_check_int":"設定の一つの整数値を範囲と倍数で確かめ、問題があれば problems に入れる"},
#  "処理":["キーが無ければ問題に入れて終わる","整数でなければ問題に入れて終わる","下限・上限の範囲を確かめる","倍数の条件があれば確かめる"],
#  "引数":{"config":"設定辞書","key":"確かめるキー","lo":"下限（この値以上）","hi":"上限（この値以下、None なら上限なし）","problems":"問題の文言を追加する一覧","multiple":"倍数の条件（既定 1 は条件なし）"},
#  "戻り値":"なし（problems に追加する）",
#  "副作用":"problems の一覧に文言を追加する"}
def _check_int(config, key, lo, hi, problems, multiple=1):
    if key not in config:
        problems.append(key + " が指定されていません")
        return
    value = config[key]
    if not _is_int(value):
        problems.append(key + " は整数で指定してください")
        return
    if value < lo or (hi is not None and value > hi):
        if hi is None:
            problems.append(key + " は " + str(lo) + " 以上の整数で指定してください")
        else:
            problems.append(key + " は " + str(lo) + " 〜 " + str(hi) + " の整数で指定してください")
        return
    if value % multiple != 0:
        problems.append(key + " は " + str(multiple) + " の倍数で指定してください")


# {"責務":{"validate_config":"TAH の設定辞書が必須キーと値の範囲を満たすか検査する"},
#  "処理":["辞書か確かめ、辞書でなければ理由を返して終わる","必須キーの有無と各値の型・範囲を確かめる","pattern を解析し、層の数が n_layers と一致するか確かめる","問題が一つも無ければ ok を True にする"],
#  "引数":{"config":"設定辞書（必須キー n_layers・pattern・heads・head_dim・context）"},
#  "戻り値":{"ok":"問題が無ければ True","problems":"問題の日本語の理由の一覧（無ければ空）"},
#  "副作用":"なし",
#  "エラー":"例外は投げない。不正な型や範囲外は problems に入れる",
#  "補足":["n_layers は 1〜512、heads は 1〜128、head_dim は 8〜512 で 8 の倍数、context は 1 以上","pattern が文字列でない、または M・W・G 以外を含む時も problems に入れる"]}
def validate_config(config):
    if not isinstance(config, dict):
        return {"ok": False, "problems": ["設定は辞書で指定してください"]}

    problems = []

    # 必須キーの範囲と型を一つずつ確かめる
    _check_int(config, "n_layers", 1, 512, problems)
    _check_int(config, "heads", 1, 128, problems)
    _check_int(config, "head_dim", 8, 512, problems, multiple=8)
    _check_int(config, "context", 1, None, problems)

    # 層の配置と層の数が一致するか確かめる
    if "pattern" not in config:
        problems.append("pattern が指定されていません")
    elif not isinstance(config["pattern"], str):
        problems.append("pattern は文字列で指定してください")
    else:
        try:
            parsed = parse_pattern(config["pattern"])
        except ValueError as e:
            problems.append(str(e))
        else:
            n_layers = config.get("n_layers")
            if _is_int(n_layers) and parsed["count"] != n_layers:
                problems.append(
                    "pattern の層の数 " + str(parsed["count"]) + " が n_layers の " + str(n_layers) + " と一致しません"
                )

    return {"ok": len(problems) == 0, "problems": problems}
