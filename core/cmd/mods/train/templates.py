# 書式のひな形の一覧と差し込みの関数（U2009）。本文の {語} を values の値に置き換える。
# {"責務":{"module":"ひな形の一覧（名前・本文・差し込みの語）を持ち、名前を指定して差し込んだ文字列を作る"},
#  "処理":["名前がひな形の一覧にあるか調べ、無ければ ValueError","本文の {語} を順に探し、values に無い語があれば ValueError","値を一度だけ差し込み、差し込んだ値の中の {語} は再び置き換えない"],
#  "引数":{"name":"ひな形の名前（議事録・報告書・お礼状のいずれか）","values":"差し込みの語から値（文字列）への辞書"},
#  "戻り値":{"型":"str","内容":"差し込みを終えた本文"},
#  "副作用":{"ファイル":"なし（文字列を返すだけ）"},
#  "エラー":{"ValueError":"名前が未知の時、差し込みの語が values に無い時、values が辞書でない時、値が文字列でない時"}}
import re

# 差し込みの語の形（{語} の形。語は英字・数字・アンダースコアと日本語の文字）
_SLOT_RE = re.compile(r"\{([^{}\s]+)\}")

# ひな形の一覧。各項目は本文（body）と差し込みの語（slots）を持つ
TEMPLATES = {
    "議事録": {
        "body": "# 議事録\n\n日付：{日付}\n件名：{件名}\n出席者：{出席者}\n\n## 決定事項\n\n{決定事項}\n\n## 次回予定\n\n{次回予定}\n",
        "slots": ("日付", "件名", "出席者", "決定事項", "次回予定"),
    },
    "報告書": {
        "body": "# 報告書\n\n件名：{件名}\n提出先：{提出先}\n提出者：{提出者}\n\n## 概要\n\n{概要}\n\n## 結果\n\n{結果}\n",
        "slots": ("件名", "提出先", "提出者", "概要", "結果"),
    },
    "お礼状": {
        "body": "{宛名} 様\n\n{挨拶}\n\n{本文}\n\n{結びの言葉}\n\n{日付}\n{差出人}\n",
        "slots": ("宛名", "挨拶", "本文", "結びの言葉", "日付", "差出人"),
    },
}


# {"責務":{"list_names":"ひな形の名前の一覧を返す"},
#  "処理":["ひな形の一覧の名前を、登録の順に並べて返す"],
#  "引数":{},
#  "戻り値":{"型":"list","内容":"ひな形の名前（str）の一覧"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def list_names():
    # 登録の順に名前を並べる（辞書の挿入順）
    return list(TEMPLATES.keys())


# {"責務":{"render":"ひな形の本文に差し込みの語の値を入れて、完成した文字列を作る"},
#  "処理":["名前がひな形の一覧にあるか調べ、無ければ ValueError","values が辞書か調べる","本文の {語} を一度の走査で値に置き換え、欠けた語があれば ValueError"],
#  "引数":{"name":"ひな形の名前（TEMPLATES の鍵）","values":"差し込みの語から値（文字列）への辞書。余分な鍵は無視する"},
#  "戻り値":{"型":"str","内容":"差し込みを終えた本文"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"name が未知の時、values が辞書でない時、差し込みの語が values に無い時、値が文字列でない時"}}
def render(name, values):
    # 未知の名前は本文を作れないので拒否する
    if not isinstance(name, str) or name not in TEMPLATES:
        raise ValueError("未知のひな形の名前です: %r" % (name,))
    if not isinstance(values, dict):
        raise ValueError("values は辞書にしてください")

    body = TEMPLATES[name]["body"]

    # 本文の語を一度だけ走査し、欠けた語は拒否する（差し込んだ値の中の {語} は再び置き換えない）
    def _replace(match):
        slot = match.group(1)
        if slot not in values:
            raise ValueError("差し込みの語 %r の値がありません" % slot)
        value = values[slot]
        if not isinstance(value, str):
            raise ValueError("差し込みの語 %r の値は文字列にしてください" % slot)
        return value

    return _SLOT_RE.sub(_replace, body)
