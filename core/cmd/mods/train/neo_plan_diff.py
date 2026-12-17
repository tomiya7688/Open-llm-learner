# Neo の計画（辞書）の差分を求める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 比べる鍵は両方の辞書の鍵の和集合とし、並べ替えてから順に比べる。並べられない鍵（型が混ざる）は sorted の TypeError にする
# 判断: 片方にしか無い鍵は差ありとし、無い側の値は None にする（値が None の鍵と、鍵が無いことは区別する）
# 判断: 値の比べ方は == による一致とし、深い比較や型の変換はしない
# 判断: 差が無ければ空の一覧を返す

from __future__ import annotations


# {"責務":{"diff_plans":"2 つの計画の辞書を鍵ごとに比べ、値が違う鍵の一覧を返す"},
#  "処理":["before と after が辞書か確かめ、違えば TypeError にする","両方の鍵の和集合を並べ替える","鍵ごとに、両方にあって値が同じなら飛ばす","それ以外（値が違う、片方にしか無い）を一覧に入れる"],
#  "引数":{"before":"変更前の計画の辞書","after":"変更後の計画の辞書"},
#  "戻り値":"差の一覧。各要素は {\"key\": 鍵, \"before\": 値 or None, \"after\": 値 or None}。鍵の順に並ぶ。同じなら []",
#  "副作用":"なし（引数の辞書は変えない）",
#  "エラー":{"TypeError":"before か after が辞書でない時、または鍵の型が混ざって並べられない時"},
#  "補足":["空の辞書同士を比べると [] を返す"]}
def diff_plans(before: dict, after: dict) -> list[dict]:
    # 辞書かどうかを確かめる
    if not isinstance(before, dict) or not isinstance(after, dict):
        raise TypeError("before と after は辞書で指定してください")

    differences = []
    # 両方の鍵の和集合を並べ替えて、順に比べる
    for key in sorted(set(before) | set(after)):
        in_before = key in before
        in_after = key in after
        before_value = before[key] if in_before else None
        after_value = after[key] if in_after else None

        # 両方にあり、値が同じなら差は無い
        if in_before and in_after and before[key] == after[key]:
            continue

        differences.append({"key": key, "before": before_value, "after": after_value})

    return differences
