# 方言の変換（U2105）。関西・東北の代表的な語だけを、作者が決めた小さな対応表で置き換える。
# 対応表は網羅していない。表に無い語、文脈による判定、活用の変化、話者の判定は扱わない。
# {"責務":{"module":"地域ごとの対応表の保持、標準語と方言の相互変換、置換箇所の一覧の作成"},
#  "処理":["地域名を検査する","対応表から語の長い順に正規表現を作る","文を左から一度だけ走査し、一致した語を置き換える","置換箇所の元の位置と語を記録する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},
#  "補足":["対応表の語は文字列として一致させる。日本語の語の境界は解析しないため、表の語を含む別の語も置き換わりうる","置換は一度だけ行い、置換後の語は再度走査しない","対応表の方言の語は地域ごとに重複させない（逆変換が一意になるように）"]}

import re

# 地域の名前の一覧。この二つ以外は ValueError にする
REGIONS = ("kansai", "tohoku")
# 各地域の対応表の件数の上限（設計 U2105）
MAX_ENTRIES = 20

# 関西の代表的な語の対応表（標準語 → 関西の語）。作者が決めた語だけで、網羅はしない
KANSAI_TABLE = {
    "ありがとう": "おおきに",
    "本当": "ほんま",
    "やっぱり": "やっぱし",
    "捨てる": "ほかす",
    "どうして": "なんで",
    "面白い": "おもろい",
    "違う": "ちゃう",
    "だめ": "あかん",
    "そうだ": "せや",
    "じゃあ": "ほな",
    "一度": "いっぺん",
    "たくさん": "ぎょうさん",
    "いくら": "なんぼ",
}

# 東北の代表的な語の対応表（標準語 → 東北の語）。作者が決めた語だけで、網羅はしない
TOHOKU_TABLE = {
    "頑張る": "けっぱる",
    "可愛い": "めんこい",
    "めちゃくちゃ": "わや",
    "意地っ張り": "じょっぱり",
    "わからない": "わがんね",
    "冷たい": "しゃっこい",
    "とうもろこし": "とうきび",
    "どうして": "なじょして",
    "ずるい": "ずっこい",
    "温かい": "ぬくい",
    "そうしたら": "ほだら",
}

# 地域と向きごとの（正規表現, 対応）の保存先。一度作った規則を使い回すための入れ物
_RULE_CACHE = {}


# {"責務":{"_table_for":"地域名に対応する標準語 → 地域の語の対応表を返す"},
#  "処理":["kansai なら関西の表を返す","tohoku なら東北の表を返す","それ以外は ValueError にする"],
#  "引数":{"region":"地域名（文字列）"},"戻り値":"対応表の辞書（標準語 → 地域の語）",
#  "エラー":{"ValueError":"kansai でも tohoku でもない（None や真偽値を含む）"}}
def _table_for(region):
    # 文字列でない地域名は、比較の前に拒否する（True などが紛れ込まないように）
    if not isinstance(region, str):
        raise ValueError("region は kansai か tohoku にしてください")
    if region == "kansai":
        return KANSAI_TABLE
    if region == "tohoku":
        return TOHOKU_TABLE
    raise ValueError("region は kansai か tohoku にしてください")


# {"責務":{"_rule":"地域と向きに応じて、置換する語の正規表現と語の対応を返す"},
#  "処理":["作成済みの規則があればそれを返す","対応表から向きに応じた対応（置換前 → 置換後）を作る","方言の語が重複していれば ValueError にする","語を長い順に並べて正規表現を作り、保存する"],
#  "引数":{"region":"地域名","direction":"to_dialect（標準語 → 方言）か to_standard（方言 → 標準語）"},
#  "戻り値":"（正規表現, 置換前 → 置換後の辞書）の組",
#  "エラー":{"ValueError":"地域名が不正、または対応表の方言の語が重複している"}}
def _rule(region, direction):
    key = (region, direction)
    if key in _RULE_CACHE:
        return _RULE_CACHE[key]
    table = _table_for(region)
    # 向きに応じて、置換前の語から置換後の語への対応を作る
    if direction == "to_dialect":
        pairs = dict(table)
    else:
        # 逆変換は、方言の語を標準語へ戻す。方言の語が重複すると一意に戻せないので拒否する
        pairs = {}
        for standard, dialect in table.items():
            if dialect in pairs:
                raise ValueError("対応表の方言の語が重複しています")
            pairs[dialect] = standard
    # 長い語を先に試すため、語の長さの降順で並べる（同じ位置で短い語に負けないように）
    keys = sorted(pairs, key=len, reverse=True)
    pattern = re.compile("|".join(re.escape(k) for k in keys))
    _RULE_CACHE[key] = (pattern, pairs)
    return _RULE_CACHE[key]


# {"責務":{"_convert":"文章中の対応表の語を置き換え、置換箇所の一覧を作る"},
#  "処理":["文字列かを検査する","地域と向きに応じた規則を取る","文を左から一度だけ走査し、一致した語を置換後の語にする","置換箇所の元の位置・元の語・置換後の語を記録する"],
#  "引数":{"text":"変換する文（文字列）","region":"地域名","direction":"to_dialect か to_standard"},
#  "戻り値":{"text":"変換後の文","changes":"置換箇所の一覧（from・to・position。position は入力文の 0 始まりの文字位置）"},
#  "エラー":{"TypeError":"text が文字列でない","ValueError":"地域名が不正"}}
def _convert(text, region, direction):
    # 文字列でなければ変換できないので拒否する
    if not isinstance(text, str):
        raise TypeError("text は文字列にしてください")
    pattern, pairs = _rule(region, direction)
    out = []
    changes = []
    # まだ出力していない入力の位置
    last = 0
    for m in pattern.finditer(text):
        src = m.group(0)
        dst = pairs[src]
        # 一致の前の文字列はそのまま出す
        out.append(text[last:m.start()])
        out.append(dst)
        changes.append({"from": src, "to": dst, "position": m.start()})
        last = m.end()
    # 最後の一致より後の文字列を足す
    out.append(text[last:])
    return {"text": "".join(out), "changes": changes}


# {"責務":{"to_standard":"方言の語を、対応表に従って標準語へ置き換える"},
#  "処理":["_convert で方言 → 標準語の向きに変換する"],
#  "引数":{"text":"変換する文（文字列）","region":"kansai か tohoku"},
#  "戻り値":{"text":"標準語に置き換えた文","changes":"置換箇所の一覧（from は方言の語、to は標準語、position は元の位置）"},
#  "エラー":{"ValueError":"region が kansai でも tohoku でもない","TypeError":"text が文字列でない"},
#  "補足":["対応表に無い語は触らない","文脈による判定や活用の変化は扱わない"]}
def to_standard(text, region):
    return _convert(text, region, "to_standard")


# {"責務":{"to_dialect":"標準語を、対応表に従って地域の語へ置き換える"},
#  "処理":["_convert で標準語 → 方言の向きに変換する"],
#  "引数":{"text":"変換する文（文字列）","region":"kansai か tohoku"},
#  "戻り値":{"text":"地域の語に置き換えた文","changes":"置換箇所の一覧（from は標準語、to は方言の語、position は元の位置）"},
#  "エラー":{"ValueError":"region が kansai でも tohoku でもない","TypeError":"text が文字列でない"},
#  "補足":["対応表に無い語は触らない","文脈による判定や活用の変化は扱わない"]}
def to_dialect(text, region):
    return _convert(text, region, "to_dialect")
