# Neo の手法の登録簿を、表示用の行の一覧にする純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリと同じフォルダの neo_status_gate のみ。
# 判断: 行は手法の id の順（文字列の昇順）に並べる
# 判断: default は neo_status_gate.gate_default の allowed をそのまま使う（検証済みの手法だけが True になる）
# 判断: 各手法の仕様は辞書でなければ TypeError、kind と verified が無ければ ValueError にする
# 判断: 登録簿の鍵（手法の id）は文字列だけを受け付け、それ以外は TypeError にする

from __future__ import annotations

from neo_status_gate import gate_default

# 判断: 表に出すために仕様の辞書に必ず含むキーの一覧
REQUIRED_KEYS = ("kind", "verified")


# {"責務":{"method_rows":"手法の登録簿から、id 順の表示用の行の一覧を作る"},
#  "処理":["registry が辞書か確かめる","id を文字列の昇順に並べる","各手法の仕様が辞書で、kind と verified があるか確かめる","id・kind・verified と、既定の組み合わせに入れるかの判定を 1 行にまとめる"],
#  "引数":{"registry":"neo_method_registry.register_method で作る {id: spec} の辞書"},
#  "戻り値":{"rows":"id 順に並んだ行の配列。各行は id・kind・verified・default のキーを持つ辞書"},
#  "副作用":"なし（引数の registry は変えない）",
#  "エラー":{"TypeError":"registry が辞書でない時、id が文字列でない時、または仕様が辞書でない時、verified が bool でない時","ValueError":"仕様に kind か verified が無い時、または仕様に id が無い時（gate_default が検査する）"},
#  "補足":["空の登録簿なら空の配列を返す"]}
def method_rows(registry: dict) -> list[dict]:
    # 登録簿は辞書で受け取る
    if not isinstance(registry, dict):
        raise TypeError("registry は dict で指定してください")

    # id を文字列の昇順に並べて、順に行にする
    rows = []
    for method_id in sorted(registry):
        if not isinstance(method_id, str):
            raise TypeError("手法の id は文字列で指定してください")

        # 仕様は辞書で、表に出すキーが揃っている必要がある
        spec = registry[method_id]
        if not isinstance(spec, dict):
            raise TypeError("手法の仕様は辞書で指定してください: " + method_id)
        missing = [key for key in REQUIRED_KEYS if key not in spec]
        if missing:
            raise ValueError("仕様に必須キーがありません (" + method_id + "): " + ", ".join(missing))

        # 既定の組み合わせに入れてよいかを、検証状態から判定する
        allowed = gate_default(spec)["allowed"]
        rows.append({"id": method_id, "kind": spec["kind"], "verified": spec["verified"], "default": allowed})

    return rows
