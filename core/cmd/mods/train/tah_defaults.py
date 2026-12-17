# TAH の既定値と利用者の上書きを合成する純粋な関数。読み込みやファイル I/O はしない（辞書は引数で受け取る）。標準ライブラリのみ。
# 判断: 既定値に無いキーは、まとめて一度に ValueError にし、綴りの確認をしやすくする
# 判断: 上書きの値が None の時は既定値をそのまま使う（上書きを無視する）
# 判断: 戻り値の値は deepcopy で複製し、既定値や上書きの元の辞書とは共有しない

import copy


# {"責務":{"merge_defaults":"既定値に利用者の上書きを重ね、新しい辞書を返す"},
#  "処理":["defaults と overrides が辞書か確かめる","overrides のキーが defaults にあるか確かめ、無ければまとめて ValueError にする","defaults を deepcopy して新しい辞書を作る","overrides の値が None でなければ、その値の deepcopy で置き換える"],
#  "引数":{"defaults":"既定値の辞書（元は変えない）","overrides":"利用者の上書きの辞書（元は変えない）"},
#  "戻り値":"既定値に上書きを重ねた新しい辞書",
#  "副作用":"なし（引数の辞書は変えない）",
#  "エラー":{"TypeError":"defaults または overrides が辞書でない時","ValueError":"overrides に defaults に無いキーがある時（綴りの間違いを防ぐため）"},
#  "補足":["値が None の上書きは既定値を使う","キーの順は defaults の順を保つ"]}
def merge_defaults(defaults, overrides):
    if not isinstance(defaults, dict):
        raise TypeError("defaults は辞書で指定してください")
    if not isinstance(overrides, dict):
        raise TypeError("overrides は辞書で指定してください")

    # 既定値に無いキーは綴りの間違いの可能性があるため、変更の前にまとめて止める
    unknown = [key for key in overrides if key not in defaults]
    if unknown:
        names = ", ".join(str(key) for key in unknown)
        raise ValueError("既定値に無いキーがあります。綴りを確かめてください: " + names)

    # 元の辞書を変えないよう、既定値を複製してから上書きする
    merged = copy.deepcopy(defaults)
    for key, value in overrides.items():
        if value is None:
            continue
        merged[key] = copy.deepcopy(value)
    return merged
