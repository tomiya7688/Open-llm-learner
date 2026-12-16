# 雛形の一覧の名前順の並べ替え（U4140）。
# 雛形の本文は読むだけで、変更しない。描画と外部通信は行わない。標準ライブラリと templates だけを使う。
import templates


# {"責務":{"sorted_template_names":"雛形の名前を五十音（Unicode の順）に並べて返す"},
#  "処理":["names が省略されたら templates.TEMPLATES の名前を使う","名前が str であり、重複が無いことを確かめる","Unicode の順に並べ、新しい list として返す"],
#  "引数":{"names":"並べる雛形の名前の一覧（省略時は templates.TEMPLATES の鍵）"},
#  "戻り値":{"型":"list","内容":"名前（str）を Unicode の順に並べた新しい list"},
#  "副作用":{"ファイル":"なし（引数の list は変えない）"},
#  "エラー":{"ValueError":"名前が str でない・同じ名前が重複する場合"}}
def sorted_template_names(names=None):
    # 省略時は登録済みの雛形の名前を対象にする
    if names is None:
        names = list(templates.TEMPLATES.keys())
    # 名前は文字列だけで、同じ名前が二つ無いことを確かめる
    seen = set()
    for name in names:
        if not isinstance(name, str):
            raise ValueError("雛形の名前は文字列で指定してください")
        if name in seen:
            raise ValueError(f"雛形の名前が重複しています: {name}")
        seen.add(name)
    # Unicode の順に並べ、引数の list を変えないように新しい list を返す
    return sorted(names)
