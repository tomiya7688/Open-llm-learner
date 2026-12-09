# 生成の打ち切り条件（stop）。指定された文字列が出力に現れたら、そこで生成を止めて、その直前までを返す。
# {"責務":{"module":"停止の文字列を検査し、出力の途中で停止の文字列を見つけて切る（サンプリングの規則は変えない）"},
#  "処理":["check_stops: 停止の一覧（空でない文字列・最大 8 件・各 32 文字以内）を検査する","cut_at_stop: 全体の文字列を、最初の停止の文字列の手前で切る","StreamStopper: 字の流れに対して、停止の文字列の一部を持ち越しながら安全な分だけ返す"],
#  "補足":"停止の文字列は出力の側で扱う。生成の乱数の規則を変えないので、同じ seed の結果は停止の有無で前半が一致する。"}

MAX_STOPS = 8
MAX_STOP_CHARS = 32


class StopGeneration(Exception):
    # {"責務":{"StopGeneration":"停止の文字列を見つけたので生成を途中で止める合図（配信の中で捕まえる）"}}
    pass


# {"責務":{"check_stops":"停止の一覧を検査し、そのまま返す"},
#  "引数":{"stop":"停止の文字列の一覧（省略は空の一覧）"},
#  "戻り値":"検査済みの一覧",
#  "エラー":"配列でない・空でない文字列でない・件数や長さの上限超えは ValueError"}
def check_stops(stop):
    if stop is None:
        return []
    if not isinstance(stop, list) or len(stop) > MAX_STOPS:
        raise ValueError("stop は 8 件以内の文字列の配列にしてください")
    for s in stop:
        if not isinstance(s, str) or not s or len(s) > MAX_STOP_CHARS:
            raise ValueError("stop の各文字列は空でなく 32 文字以内にしてください")
    return list(stop)


# {"責務":{"cut_at_stop":"文字列を、最初に現れる停止の文字列の手前で切る"},
#  "処理":["各停止の文字列の位置を探す","最も前にある位置で切る","切ったかどうかを返す"],
#  "引数":{"text":"生成した文字列","stops":"停止の文字列の一覧"},
#  "戻り値":{"text":"停止の手前までの文字列","stopped":"停止の文字列を見つけたか"}}
def cut_at_stop(text, stops):
    found = [text.find(s) for s in stops if s and s in text]
    if not found:
        return {"text": text, "stopped": False}
    return {"text": text[:min(found)], "stopped": True}


class StreamStopper:
    # {"責務":{"__init__":"停止の一覧を受け取り、持ち越しの字を空にする"},"引数":{"stops":"停止の文字列の一覧"}}
    def __init__(self, stops):
        self.stops = list(stops)
        self.hold_len = max((len(s) for s in self.stops), default=1) - 1
        self.held = ""
        self.done = False

    # {"責務":{"feed":"字の流れを受け取り、今は安全に返せる分の文字列を返す。停止を見つけたら done を立てる"},
    #  "引数":{"piece":"新しく出た文字列"},"戻り値":"今返してよい文字列",
    #  "副作用":{"状態":"持ち越しの字と done を更新する"}}
    def feed(self, piece):
        if self.done:
            return ""
        self.held += piece
        hits = [self.held.find(s) for s in self.stops if s in self.held]
        if hits:
            out = self.held[:min(hits)]
            self.held = ""
            self.done = True
            return out
        # 停止の文字列の先頭になりうる字だけを持ち越す（字数が足りない時は負の添字で切らない）
        start = max(0, len(self.held) - self.hold_len)
        out = self.held[:start]
        self.held = self.held[start:]
        return out

    # {"責務":{"finish":"生成が終わった時に、持ち越していた字を返す（停止で終わった時は空）"},
    #  "戻り値":"最後に返す文字列","副作用":{"状態":"持ち越しを空にする"}}
    def finish(self):
        out = "" if self.done else self.held
        self.held = ""
        return out
