# ふりがな（ルビ）の表示（U2001）。利用者が書いた「漢字(かな)」の形を <ruby> の HTML に変える。
# {"責務":{"module":"「漢字(かな)」の形を <ruby> に変え、出力の文字をエスケープする。辞書は持たず、書かれた読みだけを使う"},
#  "処理":["漢字の並びと、直後の括弧の中の仮名の組を探す","組は <ruby>漢字<rp>(</rp><rt>かな</rt><rp>)</rp></ruby> に変える","それ以外の文字は html.escape で書く"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import html
import re

# 漢字（CJK 統合漢字・拡張 A・互換漢字・々）の並びと、続く括弧の中の仮名（平仮名・片仮名・長音・ゝゞ）を組にして探す正規表現
# 括弧は半角の ( と ) だけを対象にする（設計の書式どおり）
_RUBY_PATTERN = re.compile(
    r"([一-鿿㐀-䶿豈-﫿々]+)\(([ぁ-ゖゝゞァ-ヺー]+)\)"
)


def to_ruby_html(text):
    # {"責務":{"to_ruby_html":"「漢字(かな)」を <ruby> の HTML に変える。対応しない形はそのまま残す"},
    #  "処理":["組の位置を正規表現で順に探す","組の前後の文字は html.escape で書く","組は <ruby> に変える"],
    #  "引数":{"text":"利用者が書いた本文（文字列）"},
    #  "戻り値":{"str":"ふりがなを <ruby> にした HTML の文字列。空の入力は空の文字列"},
    #  "副作用":{"ファイル":"なし"},
    #  "エラー":{"TypeError":"text が文字列でない時"}}
    if not isinstance(text, str):
        raise TypeError("text は文字列で渡してください")
    # 組を見つけるたびに、前の位置から組の手前までの文字を書き、組は <ruby> にする
    out = []
    pos = 0
    for m in _RUBY_PATTERN.finditer(text):
        # 組の手前の文字（括弧の不一致などを含む）はエスケープして残す
        out.append(html.escape(text[pos:m.start()]))
        base = html.escape(m.group(1))
        kana = html.escape(m.group(2))
        out.append("<ruby>%s<rp>(</rp><rt>%s</rt><rp>)</rp></ruby>" % (base, kana))
        pos = m.end()
    # 最後の組より後ろの文字を書く
    out.append(html.escape(text[pos:]))
    return "".join(out)
