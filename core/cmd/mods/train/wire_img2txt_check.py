# 画像から説明文を作る既存の関数 img2txt_generate を、操作の規格（dict で受けて dict で返す）で呼ぶ薄い層（utility_img2txt_op）。
# {"責務":{"module":"img2txt.img2txt_generate を、学習済みの model_dir・画素・最大の token 数で呼ぶ。学習済みモデルは作らない"},
#  "処理":["params が dict でなければ TypeError にする","model_dir が空でない文字列か検査する","pixels が濃淡（H×W、0〜255 の整数）で縦横が 4 の倍数か検査する","max_new_tokens が 1 以上の整数か検査する","img2txt_generate の戻り値（{\"text\": 文字列}）をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"img2txt_generate が model_dir の成果物を読む（書き込みはしない）","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーの欠落・型の誤り・範囲の誤りの時、または img2txt_generate が成果物や画像の誤りを検出した時"}}
import img2txt

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_img2txt_op"

# 画像の縦横の単位（img2txt.PATCH と同じ値。モジュールの読込を軽くするため、ここにも書く）
_PATCH = 4


# {"責務":"model_dir が空でない文字列かを確かめる","処理":["キーが無ければ ValueError にする","値が文字列でなければ ValueError にする","空白だけ・NUL を含む時は ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"なし","内容":"検査を通れば何も返さない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"無い・文字列でない・空・NUL を含む時"}}
def _check_model_dir(params):
    if "model_dir" not in params:
        raise ValueError("model_dir が必要です（学習済みモデルのフォルダ）")
    value = params["model_dir"]
    if not isinstance(value, str) or value.strip() == "" or "\0" in value:
        raise ValueError("model_dir は空でない文字列（学習済みモデルのフォルダ）で指定してください")


# {"責務":"pixels が濃淡の画像（H×W、0〜255 の整数の二次元配列）で、縦横が 4 の倍数かを確かめる","処理":["キーが無ければ ValueError にする","list で空でなく、各行が同じ長さの list か確かめる","各画素が bool を除く 0〜255 の整数か確かめる","縦横が 4 の倍数か確かめる（img2txt のパッチの大きさ）"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"なし","内容":"検査を通れば何も返さない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"無い・形が二次元でない・画素が範囲外・縦横が 4 の倍数でない時"}}
def _check_pixels(params):
    if "pixels" not in params:
        raise ValueError("pixels が必要です（濃淡の画像の二次元配列）")
    pixels = params["pixels"]
    if not isinstance(pixels, list) or not pixels:
        raise ValueError("pixels は 0〜255 の整数の二次元配列（行の list）で指定してください")
    width = None
    for row in pixels:
        if not isinstance(row, list) or not row:
            raise ValueError("pixels の各行は空でない list にしてください")
        if width is None:
            width = len(row)
        if len(row) != width:
            raise ValueError("pixels の行の長さがそろっていません")
        for px in row:
            if isinstance(px, bool) or not isinstance(px, int) or not 0 <= px <= 255:
                raise ValueError("pixels の画素は 0〜255 の整数にしてください")
    if len(pixels) % _PATCH or width % _PATCH:
        raise ValueError(f"画像の縦横は {_PATCH} の倍数にしてください")


# {"責務":"max_new_tokens が 1 以上の整数かを確かめる","処理":["キーが無ければ ValueError にする","bool・整数以外は ValueError にする","1 より小さい時は ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"なし","内容":"検査を通れば何も返さない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"無い・整数でない・1 未満の時"}}
def _check_max_new_tokens(params):
    if "max_new_tokens" not in params:
        raise ValueError("max_new_tokens が必要です（1 以上の整数）")
    value = params["max_new_tokens"]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("max_new_tokens は整数で指定してください")
    if value < 1:
        raise ValueError("max_new_tokens は 1 以上にしてください")


# {"責務":"画像から説明文を作る操作を、操作の規格（dict の入出力）で行う。学習済みモデルが無ければ img2txt_generate が ValueError にする（偽の文は作らない）","処理":["params が dict でなければ TypeError にする","model_dir・pixels・max_new_tokens の順に検査する","検査を通った値で img2txt.img2txt_generate を呼び、戻り値をそのまま返す"],"引数":{"params":"model_dir（学習済みのフォルダ）・pixels（濃淡の画像の二次元配列）・max_new_tokens（1 以上の整数）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"text\": 生成した説明文}（img2txt_generate の戻り値）"},"副作用":{"ファイル":"model_dir の成果物を読むだけ","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"検査で誤りと判定した時、または img2txt_generate が誤りと判定した時"}}
def run(params):
    # 辞書かどうかを先に確かめる
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    _check_model_dir(params)
    _check_pixels(params)
    _check_max_new_tokens(params)

    # 検査を通った値だけを既存の関数へ渡す（生成の本体は img2txt に任せる）
    return img2txt.img2txt_generate({
        "model_dir": params["model_dir"],
        "pixels": params["pixels"],
        "max_new_tokens": params["max_new_tokens"],
    })
