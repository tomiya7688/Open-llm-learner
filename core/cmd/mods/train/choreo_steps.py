# 振付のステップ列の読み取り（U3506）。「1 2 3 4 ターン」のような、数え上げ（拍）とステップ名の並びのテキストを、拍の合計と順序に変える。
# 標準ライブラリだけを使い、ファイルや外部には触れない。

import re

# 既知のステップ名。ここに無い語は未知として拒否する
KNOWN_STEPS = ("ターン", "ジャンプ", "ステップ", "ホップ", "スライド", "ひねり", "ポーズ")

# 拍の数字。ASCII の 0〜9 だけを認める（全角の数字は未知の語として拒否する）
_BEAT_RE = re.compile(r"[0-9]+")


# {"責務":"空白区切りの語を、拍（数字）とステップ名に分け、拍の合計と順序を返す。未知の語は拒否する",
#  "処理":["text が str であることを確かめる","空白（改行を含む）で語に分ける","語が ASCII の数字なら拍として数え、合計に足す","語が既知のステップ名なら、ステップの列に順に入れる","それ以外の語は ValueError にする"],
#  "引数":{"text":"空白区切りの語を並べた文字列。語は数字（拍）か既知のステップ名"},
#  "戻り値":{"dict":"beats（拍の合計の int）、steps（ステップ名の list、出現順）、items（{type, value} の list、出現順。type は beat か step）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"text が str でない場合","ValueError":"既知でない語（小数・負の数・全角の数字・未知の名前を含む）がある場合"},
#  "補足":"空の文字列は拍 0・ステップ無しとして返す。拍の数字は 0 も許す"}
def parse_steps(text):
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")

    beats = 0
    steps = []
    items = []
    # 語ごとに分類する。未知の語が一つでもあれば、その時点で拒否する
    for word in text.split():
        if _BEAT_RE.fullmatch(word):
            n = int(word)
            beats += n
            items.append({"type": "beat", "value": n})
        elif word in KNOWN_STEPS:
            steps.append(word)
            items.append({"type": "step", "value": word})
        else:
            raise ValueError(f"未知の語です: {word}")
    return {"beats": beats, "steps": steps, "items": items}
