# 利用者の雛形の登録（U4124）、記録の一行ごとの雛形の一括差し込み（U4128）、雛形の本文の文字数（U4130）を行う純粋な関数の集まり。
# 雛形は保存せず、既存の templates.TEMPLATES を変えずに、登録の結果を新しい辞書として返す。外部へ通信せず、ファイルも書かない。
# {"責務":{"template_extras":"利用者の雛形を一時的に登録し、記録から本文を一括で作り、本文の文字数を数える"},
#  "処理":["登録は既存の一覧を複写して新しい項目を足し、元の一覧は書き換えない","一括差し込みは templates.render を一件ごとに使い、エラーには行番号を付ける","文字数は改行（LF・CR）を除いて数える"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし","元データ":"templates.TEMPLATES を書き換えない"}}
import re

import templates

# 雛形の本文に現れる差し込みの語（{語} の形）を探す正規表現。templates.py の内部の定義と同じ形
_SLOT_RE = re.compile(r"\{([^{}\s]+)\}")


# {"責務":{"register_template":"利用者の雛形を、既存の一覧の複写に一時的に足して返す。保存はしない"},
#  "処理":["名前が空文字や文字列以外なら ValueError","本文が文字列でなければ ValueError","語の一覧が文字列の並びでなければ ValueError","本文の {語} が語の一覧に無ければ ValueError","既存の一覧（base、無ければ templates.TEMPLATES）を複写し、同じ名前が既にあれば ValueError","複写に新しい項目を足して返す"],
#  "引数":{"name":"雛形の名前（空でない文字列）","body":"雛形の本文。差し込みの語を {語} の形で書く","slots":"差し込みの語の並び（文字列の列）","base":"複写元の一覧。省略時は templates.TEMPLATES"},
#  "戻り値":{"型":"dict","内容":"名前から {body, slots} への辞書。複写元と別の新しい辞書"},
#  "副作用":{"ファイル":"なし","元データ":"base と templates.TEMPLATES を書き換えない"},
#  "エラー":{"ValueError":"名前・本文・語の形が正しくない時、本文に語の一覧に無い {語} がある時、名前が既存と重複する時"}}
def register_template(name, body, slots, base=None):
    # 名前は空でない文字列だけを受け付ける
    if not isinstance(name, str) or name == "":
        raise ValueError("雛形の名前は空でない文字列にしてください")
    if not isinstance(body, str):
        raise ValueError("雛形の本文は文字列にしてください")
    # 語の並びは、文字列だけからなる列でなければならない（文字列そのものや列でない値は拒否する）
    if isinstance(slots, str) or not isinstance(slots, (list, tuple)):
        raise ValueError("差し込みの語は文字列の並び（list か tuple）にしてください")
    if not all(isinstance(s, str) for s in slots):
        raise ValueError("差し込みの語は文字列の並びにしてください")
    slot_list = tuple(slots)

    # 本文の {語} は、すべて語の一覧に宣言されていなければならない
    for found in _SLOT_RE.findall(body):
        if found not in slot_list:
            raise ValueError("本文の差し込みの語 %r が語の一覧にありません" % found)

    source = templates.TEMPLATES if base is None else base
    # 同じ名前が既にあれば、上書きせずに拒否する
    if name in source:
        raise ValueError("雛形の名前が重複しています: %s" % name)

    # 複写して足すので、元の一覧は変わらない
    registry = {key: dict(value) for key, value in source.items()}
    registry[name] = {"body": body, "slots": slot_list}
    return registry


# {"責務":{"render_rows":"記録の一行ごとに雛形を差し込み、本文の一覧を作る"},
#  "処理":["名前が templates の一覧に無ければ ValueError","records が一件ずつ辞書であるか確かめる","各件を templates.render で差し込み、一件ごとに結果を並べる","差し込みに失敗した件は、行番号（1 から）を付けた ValueError にする"],
#  "引数":{"name":"ひな形の名前（templates.list_names() の一つ）","records":"辞書のリスト。鍵は差し込みの語、値は文字列"},
#  "戻り値":{"型":"list","内容":"差し込みを終えた本文（str）の一覧。records と同じ順で同じ件数"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"名前が未知の時、件が辞書でない時、差し込みの語が欠けた時（行番号つき）、値が文字列でない時（行番号つき）"}}
def render_rows(name, records):
    # 未知の名前は、件数が 0 件でも拒否する
    if name not in templates.list_names():
        raise ValueError("未知のひな形の名前です: %r" % (name,))

    results = []
    for number, record in enumerate(records, start=1):
        # 行ごとに辞書かどうか確かめ、違えば行番号を付けて止める
        if not isinstance(record, dict):
            raise ValueError("行 %d: 件は辞書にしてください" % number)
        try:
            results.append(templates.render(name, record))
        except ValueError as error:
            # 差し込みの失敗は、どの行かが分かるように行番号を前に付ける
            raise ValueError("行 %d: %s" % (number, error))
    return results


# {"責務":{"body_length":"雛形の本文の文字数を、改行を除いて数える"},
#  "処理":["本文が文字列か確かめ、違えば ValueError","LF と CR を取り除いた長さを返す"],
#  "引数":{"body":"雛形の本文（文字列）"},
#  "戻り値":{"型":"int","内容":"改行（LF・CR）を除いた文字数。空の本文は 0"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"本文が文字列でない時"}}
def body_length(body):
    if not isinstance(body, str):
        raise ValueError("雛形の本文は文字列にしてください")
    # 改行の文字（LF と CR）は数えない。差し込みの語の {} は一文字として数える
    return len(body.replace("\r", "").replace("\n", ""))
