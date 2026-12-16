# 表札の文字の幅と文字間の余白を出す（U5006）。板の幅、文字数、両端の余白の割合を引数で受け取り、一文字の幅と文字間の余白（センチメートル）を辞書で返す。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"表札の文字の幅を板の幅と余白から求める"},
#  "処理":["_check_real: 数値で有限か確かめる","nameplate_char_width: 両端の余白を引いて文字数で割る"],
#  "補足":"判断: 余白の割合は板の幅に対する片側の割合（0 以上 0.5 未満）とする。文字間の余白は本節の式に含まれないため 0.0 cm とする。結果は小数第二位に四捨五入する。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_real":"値が bool を除く数値で有限かを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_real(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    return value


# {"責務":{"nameplate_char_width":"表札の板の幅と余白から一文字の幅を求め、文字間の余白と併せて返す"},
#  "処理":["板の幅・文字数・余白の割合を確かめる","板の幅から両端の余白（両端で板の幅の 2 倍の割合）を引く","残りを文字数で割り、小数第二位に四捨五入する"],
#  "引数":{"chars":"文字数（1 以上の整数）","board_width_cm":"板の幅（センチメートル、正の数）","margin_ratio":"片側の余白の割合（0 以上 0.5 未満）"},
#  "戻り値":{"文字の幅":"一文字の幅（センチメートル）","文字間の余白":"文字間の余白（センチメートル、0.0）"},
#  "エラー":"文字数が 1 未満または整数でない、板の幅が 0 以下、余白の割合が範囲外、または数値でない時は ValueError"}
def nameplate_char_width(chars, board_width_cm, margin_ratio):
    # 文字数は 1 以上の整数だけを受け付ける
    if isinstance(chars, bool) or not isinstance(chars, int) or chars < 1:
        raise ValueError("文字数は 1 以上の整数にしてください")
    _check_real(board_width_cm, "板の幅")
    if board_width_cm <= 0:
        raise ValueError("板の幅は 0 より大きい数にしてください")
    _check_real(margin_ratio, "余白の割合")
    if not 0 <= margin_ratio < 0.5:
        raise ValueError("余白の割合は 0 以上 0.5 未満にしてください")

    # 両端の余白を板の幅から引き、残りを文字数で割る
    usable = board_width_cm * (1 - 2 * margin_ratio)
    char_width = usable / chars

    # 表示用に小数第二位で四捨五入する（Decimal で浮動小数の誤差を避ける）
    rounded = Decimal(repr(char_width)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {"文字の幅": float(rounded), "文字間の余白": 0.0}
