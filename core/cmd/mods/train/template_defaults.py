# 書式のひな形の差し込みの既定値（第十四陣・U4141）。差し込みの語に既定値を決めておき、値が無い語には既定値を使って本文を作る。templates.TEMPLATES だけを読み、外部へ通信せず、ファイルも書かない。
import templates


# {"責務":{"render_with_defaults":"値の無い差し込みの語に既定値を使って、ひな形の本文を完成させる"},
#  "処理":["name が未知なら ValueError、values と defaults が辞書でなければ ValueError","values に無い語は defaults から既定値を取る","既定値も無い語があれば ValueError","合わせた値で templates.render を呼ぶ"],
#  "引数":{"name":"ひな形の名前（templates.TEMPLATES の鍵）","values":"差し込みの語から値（文字列）への辞書。ここに有る語は既定値より優先する","defaults":"差し込みの語から既定値（文字列）への辞書。値が無い語だけに使う"},
#  "戻り値":{"型":"str","内容":"差し込みを終えた本文"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"name が未知の時、values または defaults が辞書でない時、値も既定値も無い語がある時、値が文字列でない時"}}
def render_with_defaults(name, values, defaults):
    # 未知の名前は本文を作れないので、先に拒否する
    if not isinstance(name, str) or name not in templates.TEMPLATES:
        raise ValueError("未知のひな形の名前です: %r" % (name,))
    if not isinstance(values, dict):
        raise ValueError("values は辞書にしてください")
    if not isinstance(defaults, dict):
        raise ValueError("defaults は辞書にしてください")

    # 本文の語ごとに、値があれば値を、無ければ既定値を選ぶ
    merged = {}
    for slot in templates.TEMPLATES[name]["slots"]:
        if slot in values:
            merged[slot] = values[slot]
        elif slot in defaults:
            merged[slot] = defaults[slot]
        else:
            # 値も既定値も無い語は、本文を完成させられないので拒否する
            raise ValueError("差し込みの語 %r の値も既定値もありません" % (slot,))

    # 余分な鍵は templates.render が無視するので、そのまま渡す
    return templates.render(name, merged)
