# 画像の幅と高さが画素数の上限（小さな GPU のメモリに合わせた予算）に収まるか、両辺が 8 の正の倍数かを検査する。
# {"責務":{"module":"画像サイズ（幅・高さ）と画素数の上限を検査し、問題の一覧を返す"},
#  "処理":["引数の型（int・bool でない）を確かめ、違えば ValueError にする","max_pixels が 64 未満なら ValueError にする","幅と高さが 8 未満、または 8 の倍数でなければ問題に加える","幅×高さが max_pixels を超えたら問題に加える","問題が無ければ ok を True にする"],
#  "引数":{"width":"画像の幅（画素）","height":"画像の高さ（画素）","max_pixels":"許す画素数の上限"},
#  "戻り値":{"型":"dict","内容":"ok（問題が無ければ True）・pixels（幅×高さ）・problems（問題の説明の一覧）"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"引数が int でない（bool を含む）時、または max_pixels が 64 未満の時"},
#  "補足":"幅と高さは 8 の倍数が必要（拡散モデルの制約）。問題の一覧は検査の順（幅、高さ、画素数）に並ぶ。"}

# 両辺の最小値（拡散モデルの一辺の下限）
_MIN_SIDE = 8

# 両辺が満たすべき倍数
_MULTIPLE = 8

# 画素数の上限として許す最小値
_MIN_MAX_PIXELS = 64


# {"責務":"引数が int（bool を除く）であることを確かめる","処理":["bool なら型違いとして扱う","int でなければ型違いとして扱う","型違いなら名前を含む ValueError にする"],"引数":{"name":"引数の名前（メッセージ用）","value":"確かめる値"},"戻り値":{"型":"None","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"値が int でない時、または bool の時"}}
def _require_int(name: str, value: object) -> None:
    # bool は int の部分型だが、画像サイズとしては型違いにする
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("%s は int にしてください: %s" % (name, type(value).__name__))


# {"責務":"画像サイズと画素数の上限を検査し、ok・pixels・problems を dict で返す","処理":["3 つの引数が int であることを確かめる","max_pixels が _MIN_MAX_PIXELS 未満なら ValueError にする","幅と高さを順に、下限と倍数の条件で検査する","幅×高さが max_pixels を超えるかを検査する","問題の一覧が空なら ok を True にする"],"引数":{"width":"画像の幅（int、画素）","height":"画像の高さ（int、画素）","max_pixels":"画素数の上限（int、64 以上）"},"戻り値":{"型":"dict","内容":"ok（bool）・pixels（int、幅×高さ）・problems（str の一覧）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"引数が int でない時、または max_pixels が 64 未満の時"}}
def neo_image_pixel_budget_check(width: int, height: int, max_pixels: int) -> dict:
    # 型違いは検査の前に止める
    _require_int("width", width)
    _require_int("height", height)
    _require_int("max_pixels", max_pixels)
    # 上限が小さすぎる時は検査の意味が無いので止める
    if max_pixels < _MIN_MAX_PIXELS:
        raise ValueError("max_pixels は %d 以上にしてください: %d" % (_MIN_MAX_PIXELS, max_pixels))

    problems = []
    # 幅と高さを、下限と倍数の条件で検査する（順序は幅、高さ）
    for name, value in (("width", width), ("height", height)):
        if value < _MIN_SIDE:
            problems.append("%s が %d より小さい: %d" % (name, _MIN_SIDE, value))
        elif value % _MULTIPLE != 0:
            problems.append("%s が %d の倍数ではない: %d" % (name, _MULTIPLE, value))

    # 画素数が上限を超えるかを検査する（上限と等しい時は収まる扱い）
    pixels = width * height
    if pixels > max_pixels:
        problems.append("画素数が上限を超える: %d > %d" % (pixels, max_pixels))

    return {"ok": not problems, "pixels": pixels, "problems": problems}
