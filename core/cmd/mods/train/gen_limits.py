# 段階応答（NDJSON）の上限（最大の文字数と時間）を検査し、上限を超えたら断片を止める（Z145）。既存の max_new_tokens（1〜512）とは別に、字数と時間の上限を足す。
# {"責務":{"module":"字数・時間の上限の検査と、段階応答の断片を上限内で止める生成器・done 行の作成"},"処理":["check_limits で上限を検査する（0 以下・型違いは拒否）","limited_pieces で断片を上限内に収め、超えたら止めて state に記録する","done_doc で done 行の辞書を作る（上限で止まった時だけ stopped を付ける）"],"副作用":{"プロセス":"なし（時計は引数で差し替えられる）"}}
import time


# {"責務":{"check_limits":"段階応答の上限（最大の字数・最大の秒数）を検査する"}, "処理":["max_chars は 1 以上の整数（bool 不可）かを確かめる","max_seconds は 0 より大きい有限の数（bool 不可）かを確かめる"], "引数":{"max_chars":"最大の字数（1 以上の整数）","max_seconds":"最大の秒数（0 より大きい数）"}, "戻り値":{"limits":"検査済みの (max_chars, max_seconds) の組"}, "エラー":"整数でない・0 以下・bool・有限でない値は ValueError"}
def check_limits(max_chars, max_seconds):
    if isinstance(max_chars, bool) or not isinstance(max_chars, int) or max_chars < 1:
        raise ValueError("max_chars は 1 以上の整数にしてください")
    if isinstance(max_seconds, bool) or not isinstance(max_seconds, (int, float)):
        raise ValueError("max_seconds は 0 より大きい数にしてください")
    if not (0 < max_seconds < float("inf")):
        raise ValueError("max_seconds は 0 より大きい有限の数にしてください")
    return max_chars, float(max_seconds)


# {"責務":{"limited_pieces":"段階応答の断片を、字数と時間の上限の内で順に返す。超える前の断片までを返し、超えたら元の生成器を閉じて止める"}, "処理":["開始時刻を clock で記録する","断片ごとに、時間の超過か累計字数が max_chars を超えるかを確かめる","超えたら state の stopped を limit にして生成器を閉じ、返さない","超えなければ累計に足して yield する。最後まで行けば stopped は None"], "引数":{"pieces":"増えた文字列（str）の生成器","max_chars":"最大の字数","max_seconds":"最大の秒数","clock":"現在の秒数を返す関数（試験で差し替える。既定は time.monotonic）","state":"結果を書く辞書（省略可。stopped に None か limit を入れる）"}, "戻り値":{"pieces":"上限内の断片を順に返す生成器"}, "副作用":{"プロセス":"なし（time.monotonic は読むだけ）"}, "エラー":"上限の誤りは ValueError（最初の断片を読む前に拒否する）", "補足":["時間は断片を受け取るたびに確かめる。一つの断片を作る途中では止まらない","止めた時、累計の字数は max_chars 以下に収まる"]}
def limited_pieces(pieces, max_chars, max_seconds, clock=time.monotonic, state=None):
    max_chars, max_seconds = check_limits(max_chars, max_seconds)
    if state is None:
        state = {}
    state["stopped"] = None
    return _run_limited(pieces, max_chars, max_seconds, clock, state)


# {"責務":{"_run_limited":"limited_pieces の本体。上限を超えたら生成器を閉じて止める"}, "処理":["断片を一つずつ受け取り、時間と累計字数を確かめる","超えたら stopped を limit にして元の生成器を閉じ、終える"], "引数":{"pieces":"増えた文字列の生成器","max_chars":"最大の字数（検査済み）","max_seconds":"最大の秒数（検査済み）","clock":"現在の秒数を返す関数","state":"結果を書く辞書"}, "戻り値":{"pieces":"上限内の断片を順に返す生成器"}, "副作用":{"プロセス":"なし"}}
def _run_limited(pieces, max_chars, max_seconds, clock, state):
    start = clock()
    total = 0
    it = iter(pieces)
    for piece in it:
        # 時間を超えた、または次の断片で字数を超えるなら、この断片は返さずに止める
        if clock() - start > max_seconds or total + len(piece) > max_chars:
            state["stopped"] = "limit"
            close = getattr(it, "close", None)
            if close is not None:
                close()  # 生成を続けない（配信側の生成を止める）
            return
        total += len(piece)
        yield piece


# {"責務":{"done_doc":"段階応答の最後の done 行の辞書を作る。上限で止まった時だけ stopped を付ける"}, "処理":["stopped が limit なら {\"done\": true, \"stopped\": \"limit\"} を返す","それ以外は {\"done\": true} を返す"], "引数":{"state":"limited_pieces が書いた辞書（stopped を読む）"}, "戻り値":{"doc":"done 行の辞書"}, "副作用":{"プロセス":"なし"}}
def done_doc(state):
    if state.get("stopped") == "limit":
        return {"done": True, "stopped": "limit"}
    return {"done": True}
