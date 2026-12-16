# ボウリングのスコア（U5020）。一投ごとの倒したピンの数から、フレームごとの累計スコアを求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"一投ごとの倒したピン数から、完了したフレームの累計スコアを求める"},
#  "処理":["_check_pins: 一投のピン数が 0 以上 10 以下の整数かを確かめる","_score_tenth_frame: 十フレーム目を、残りの投球から別に採点する","bowling_score: 一〜九フレームを、ストライクとスペアの加点を次の投球から足して採点する"],
#  "補足":"判断（仮）: 得点が確定したフレームだけを返す。ストライクとスペアの加点に必要な投球が無い時は、そのフレームと以降を含めない。十フレーム目は別に採点し、ストライクとスペアの時だけ三投目を受け取る。単位は点。"}


# {"責務":{"_check_pins":"一投のピン数が整数で、0 以上 10 以下かを確かめる"},
#  "処理":["bool を含む整数以外を拒否する","0 未満または 10 を超える値を拒否する"],
#  "引数":{"pins":"倒したピンの数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_pins(pins):
    # bool は整数として扱わない
    if isinstance(pins, bool) or not isinstance(pins, int):
        raise ValueError("ピンの数は整数で指定してください")
    if pins < 0 or pins > 10:
        raise ValueError("ピンの数は 0 以上 10 以下で指定してください")


# {"責務":{"_score_tenth_frame":"十フレーム目の投球から、そのフレームの得点を求める"},
#  "処理":["残りの投球が無い時は得点を確定できないとして None を返す","ストライクなら次の二投を加える","スペアなら次の一投を加える","それ以外は二投の合計とする"],
#  "引数":{"tail":"十フレーム目以降の投球の列（すべて検査済み）"},
#  "戻り値":{"score":"十フレーム目の得点（確定しない時は None）","used":"使った投球の数"},
#  "エラー":"十フレーム目の投球の組み合わせが規則に合わない時は ValueError"}
def _score_tenth_frame(tail):
    if not tail:
        return None, 0
    first = tail[0]
    # ストライクなら、続く二投を埋め球として受け取る
    if first == 10:
        if len(tail) < 3:
            return None, 0
        second, third = tail[1], tail[2]
        # 埋め球の二投目が 10 未満なら、二投の合計は 10 以下でなければならない
        if second < 10 and second + third > 10:
            raise ValueError("十フレーム目の埋め球の合計が 10 を超えています")
        return 10 + second + third, 3
    if len(tail) < 2:
        return None, 0
    second = tail[1]
    if first + second > 10:
        raise ValueError("十フレーム目の二投の合計が 10 を超えています")
    # スペアなら埋め球の一投を受け取る
    if first + second == 10:
        if len(tail) < 3:
            return None, 0
        return 10 + tail[2], 3
    return first + second, 2


# {"責務":{"bowling_score":"投球の列から、得点が確定したフレームまでの累計スコアを求める"},
#  "処理":["各投球のピン数を確かめる","一〜九フレームを順に採点する：ストライクは次の二投、スペアは次の一投を加える","得点が確定しないフレームで止める","十フレーム目を _score_tenth_frame で採点する","十フレームの後に投球が残れば拒否する","累計を並べて表示の文を作る"],
#  "引数":{"rolls":"一投ごとの倒したピンの数の列（各要素は 0 以上 10 以下の整数）"},
#  "戻り値":{"cumulative":"確定したフレームまでの累計スコアの列（点）","unit":"単位（点）","text":"表示の文"},
#  "エラー":"投球の列が空でなく型が違う、ピン数が範囲外、フレームの組み合わせが規則に合わない、または十フレーム後に投球が残る時は ValueError"}
def bowling_score(rolls):
    # 投球の列を確かめる（リストかタプル、各投球はピン数として正しいこと）
    if not isinstance(rolls, (list, tuple)):
        raise ValueError("投球は一投ごとのピン数のリストで指定してください")
    for pins in rolls:
        _check_pins(pins)
    cumulative = []
    total = 0
    index = 0
    # 一〜九フレームを順に採点する
    for _frame in range(9):
        if index >= len(rolls):
            break
        first = rolls[index]
        if first == 10:
            # ストライク：次の二投を加える（まだ届いていなければ確定しない）
            if index + 2 >= len(rolls):
                break
            frame_score = 10 + rolls[index + 1] + rolls[index + 2]
            index += 1
        else:
            if index + 1 >= len(rolls):
                break
            second = rolls[index + 1]
            if first + second > 10:
                raise ValueError("投球の二投の合計が 10 を超えています")
            if first + second == 10:
                # スペア：次の一投を加える（まだ届いていなければ確定しない）
                if index + 2 >= len(rolls):
                    break
                frame_score = 10 + rolls[index + 2]
            else:
                frame_score = first + second
            index += 2
        total += frame_score
        cumulative.append(total)
    # 十フレーム目を、残りの投球から採点する（九フレームまでで止まった時は採点しない）
    if len(cumulative) == 9:
        tenth, used = _score_tenth_frame(rolls[index:])
        if tenth is not None:
            total += tenth
            cumulative.append(total)
            index += used
        # 十フレームの後に投球が残るのは誤り
        if tenth is not None and index < len(rolls):
            raise ValueError("十フレームの後に投球が残っています")
    text = "フレーム別の累計: " + ", ".join(str(score) for score in cumulative) + " 点"
    return {"cumulative": cumulative, "unit": "点", "text": text}
