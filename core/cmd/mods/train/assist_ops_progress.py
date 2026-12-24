# 長い評価の進み具合を読む操作（progress_status_op）。progress_status の読み出しを、操作の規格（dict で受けて dict で返す）に包む薄い層
# 学習もファイルの書き換えもしない。読むだけ。画面は gui/learn/app.js が 2 秒ごとに呼んで進みの欄に出す
import progress_status

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "progress_status_op"

# 受け付ける操作の辞書（trainer.OPS へ登録する）
OPS = {}


# {"責務":"job_id の進み具合を読み、無ければ found が偽の dict を返す","処理":["params が dict でなければ TypeError にする","job_id が文字列でなければ TypeError、空なら ValueError にする","progress_status.read で記録を読む","記録が無ければ {found: false} を、あれば done・total・fraction を返す"],"引数":{"params":"job_id（文字列）を持つ dict"},"戻り値":{"型":"dict","内容":"記録があれば {done,total,fraction}、無ければ {found: false}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時、job_id が文字列でない時","ValueError":"job_id が空、または形が不正な時"}}
def run_progress_status(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない（呼び出し側の型の誤りを早く知らせるため）
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    job_id = params.get("job_id", "")
    if not isinstance(job_id, str):
        raise TypeError("job_id は文字列にしてください")
    if job_id == "":
        raise ValueError("job_id が空です")
    snap = progress_status.read(job_id)
    # 記録が無い仕事は、まだ始まっていないか終わって片付いたものとして扱う
    if snap is None:
        return {"found": False}
    return snap


OPS[OP_NAME] = run_progress_status
