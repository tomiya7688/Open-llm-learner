# 会話を Markdown に書き出す共通関数（U1919）。役割ごとに見出しを付け、本文はそのまま入れる。
# {"責務":{"module":"{role, text} の一覧を Markdown の文字列にする（user は「あなた」、assistant は「アシスタント」の見出し）"},
#  "処理":["タイトルの改行を空白に置き換えて先頭の見出しにする","役割を見出しに変換し、未知の役割や欠けた項目は拒否する","本文は加工せずに見出しの下へ入れる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし（文字列を返すだけ）"}}
import re

# 役割の文字列から見出しへの対応（許可する役割はこの二つだけ）
ROLE_HEADINGS = {"user": "あなた", "assistant": "アシスタント"}
# 改行（CRLF・CR・LF）の並び。タイトルでは一つの空白に置き換える
_NEWLINE_RE = re.compile(r"\r\n|\r|\n")


# {"責務":{"to_markdown":"会話の一覧を Markdown の文字列にする"},
#  "処理":["title が文字列か検査し、改行を空白に置き換えて「# 」の見出しにする","messages が一覧か検査し、各項目の role と text を検査する","役割の見出しを付け、本文はそのまま続ける"],
#  "引数":{"messages":"{role, text} の一覧。role は user か assistant のみ","title":"書き出し全体のタイトル（文字列）"},
#  "戻り値":{"型":"str","内容":"タイトルの見出しと、役割ごとの見出しと本文を空行で区切った Markdown"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"title が文字列でない、messages が一覧でない、項目が辞書でない、role が user・assistant 以外、role や text が欠けている・文字列でない時"}}
def to_markdown(messages, title):
    # 先頭のタイトルを検査して、改行を空白に置き換える
    if not isinstance(title, str):
        raise ValueError("title は文字列にしてください")
    clean_title = _NEWLINE_RE.sub(" ", title)

    # 項目の一覧でなければ拒否する（文字列や辞書は一覧として扱わない）
    if not isinstance(messages, (list, tuple)):
        raise ValueError("messages は一覧にしてください")

    parts = ["# " + clean_title]
    for index, item in enumerate(messages):
        # 各項目は辞書で、role と text の両方を持つ必要がある
        if not isinstance(item, dict):
            raise ValueError("messages[%d] は辞書にしてください" % index)
        if "role" not in item or "text" not in item:
            raise ValueError("messages[%d] には role と text が必要です" % index)
        role = item["role"]
        text = item["text"]
        # 未知の役割は見出しを作れないので拒否する
        if not isinstance(role, str) or role not in ROLE_HEADINGS:
            raise ValueError("messages[%d] の role が不正です: %r" % (index, role))
        if not isinstance(text, str):
            raise ValueError("messages[%d] の text は文字列にしてください" % index)
        # 役割の見出しの下に本文をそのまま入れる
        parts.append("## " + ROLE_HEADINGS[role] + "\n\n" + text)

    return "\n\n".join(parts) + "\n"
