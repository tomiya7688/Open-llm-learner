# Neo のモデルカード用の説明行を作る純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 戻り値は「資源の階層」「層の並び」「評価」の 3 行に固定する（行の順も固定）
# 判断: 空文字列の tier・layers・name は不正として ValueError にする
# 判断: mean は bool を除く int か float とし、NaN と無限大は ValueError にする
# 判断: mean の表示は str() の結果をそのまま使い、桁の丸めはしない
# 判断: plan と results に余分な鍵があっても無視する

from __future__ import annotations

import math


# {"責務":{"_require_str":"文字列の必須鍵の型と空を確かめる"},
#  "処理":["値が str か確かめ、違えば TypeError にする","空文字列なら ValueError にする"],
#  "引数":{"name":"エラー文に出す鍵の名前","value":"確かめる値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が str でない時","ValueError":"value が空文字列の時"},
#  "補足":["card_lines の tier・layers・name の確認に使う"]}
def _require_str(name: str, value) -> None:
    # 文字列でなければ型違い
    if not isinstance(value, str):
        raise TypeError(name + " は文字列で指定してください")
    # 空の文字列は説明として意味が無いので不正
    if value == "":
        raise ValueError(name + " は空にできません")


# {"責務":{"_require_mean":"平均損失の型と有限性を確かめる"},
#  "処理":["bool を除く int か float か確かめ、違えば TypeError にする","NaN と無限大なら ValueError にする"],
#  "引数":{"value":"確かめる平均損失"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が数値でない時（bool を含む）","ValueError":"value が NaN または無限大の時"},
#  "補足":["card_lines の mean の確認に使う"]}
def _require_mean(value) -> None:
    # bool は int の一種だが、損失の値としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("mean は数値（int または float）で指定してください")
    # NaN と無限大は表示しても意味が無いので除く
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("mean は有限な数で指定してください")


# {"責務":{"card_lines":"計画と評価結果から、モデルカードの日本語の説明行を 3 行作る"},
#  "処理":["plan が辞書か確かめ、tier と layers が文字列で空でないか確かめる","results が辞書か確かめ、name が文字列で空でないか確かめ、mean が有限な数か確かめる","「資源の階層」「層の並び」「評価」の順に行を作る"],
#  "引数":{"plan":"必須鍵 tier（str）と layers（str）を持つ計画の辞書","results":"必須鍵 name（str）と mean（float または int）を持つ評価結果の辞書"},
#  "戻り値":["「資源の階層: <tier>」「層の並び: <layers>」「評価: <name> の平均損失 <mean>」の 3 行の list[str]"],
#  "副作用":"なし（引数の辞書は変えない）",
#  "エラー":{"ValueError":"必須鍵が無い時、または値が空文字列・NaN・無限大の時","TypeError":"plan・results が辞書でない時、または値の型が違う時"},
#  "補足":["戻り値は日本語の行のリストで、改行を含まない"]}
def card_lines(plan: dict, results: dict) -> list[str]:
    # 計画が辞書かを確かめる
    if not isinstance(plan, dict):
        raise TypeError("plan は辞書で指定してください")
    # 評価結果が辞書かを確かめる
    if not isinstance(results, dict):
        raise TypeError("results は辞書で指定してください")

    # 必須鍵が揃っているかを確かめる（欠けていれば ValueError）
    for key in ("tier", "layers"):
        if key not in plan:
            raise ValueError("plan に必須鍵 " + key + " がありません")
    for key in ("name", "mean"):
        if key not in results:
            raise ValueError("results に必須鍵 " + key + " がありません")

    # 各値の型と中身を確かめる
    _require_str("tier", plan["tier"])
    _require_str("layers", plan["layers"])
    _require_str("name", results["name"])
    _require_mean(results["mean"])

    # 指定の 3 行を、指定の順に作る
    return [
        "資源の階層: " + plan["tier"],
        "層の並び: " + plan["layers"],
        "評価: " + results["name"] + " の平均損失 " + str(results["mean"]),
    ]
