# 順番待ちの見積もり時間（U1318）。直近の学習の速度（1 反復の秒数）から、待ちの時間を推定する。推定であり、保証ではない。
# {"責務":{"module":"学習の進み（progress）から 1 反復の秒数を取り、それと待ちの件数から待ちの秒数を推定する。速度の記録が無ければ推定しない（None）"},
#  "処理":["seconds_per_iter_from_progress: progress の並びの末尾 2 点から 1 反復の秒数を求める","estimate_wait_seconds: 件数 × 1 反復の秒数を返す（件数 0 は 0 秒、速度が無ければ None）"],
#  "補足":"待ち行列（gpu_queue.py）は学習の反復数を持たないため、件数を『1 件あたり 1 反復』の目安として掛けている。これは粗い推定であり、実際の待ちとは一致しない。待ち行列の状態・表示は変えない",
#  "副作用":{"ファイル":"なし（読むだけ・書かない）"}}
import math

ESTIMATE_NOTE = "推定（直近の学習の速度から出した目安。実際の待ち時間とは一致しないことがある）"  # 表示用の注記


# {"責務":{"seconds_per_iter_from_progress":"学習の progress イベントの並びから、直近の 1 反復あたりの秒数を求める"},
#  "処理":["各要素の step と elapsed_seconds を読み、形が不正な要素は無いものとして飛ばす","末尾の 2 点の差から（経過秒の差）÷（step の差）を求める","2 点が無い、step が増えていない、経過秒が減っている時は None を返す"],
#  "引数":{"progress":"progress の data の一覧（順に並んだ dict。step と elapsed_seconds を持つ）"},
#  "戻り値":{"seconds_per_iter":"直近の 1 反復あたりの秒数（正の float）、または None（速度の記録が無い）"},
#  "副作用":"なし",
#  "エラー":"なし（形が不正な要素は飛ばし、例外は出さない）"}
def seconds_per_iter_from_progress(progress):
    # 形の正しい要素（step と elapsed_seconds が数値）だけを残す
    points = []
    for item in progress or []:
        if not isinstance(item, dict):
            continue
        step = item.get("step")
        elapsed = item.get("elapsed_seconds")
        if isinstance(step, bool) or isinstance(elapsed, bool):
            continue
        if not isinstance(step, (int, float)) or not isinstance(elapsed, (int, float)):
            continue
        if not (math.isfinite(step) and math.isfinite(elapsed)):
            continue
        points.append((float(step), float(elapsed)))
    if len(points) < 2:
        return None  # 2 点が無ければ速度は分からない
    (s0, e0), (s1, e1) = points[-2], points[-1]
    if s1 <= s0 or e1 < e0:  # step が進んでいない、または経過秒が戻っている時は信用しない
        return None
    seconds = (e1 - e0) / (s1 - s0)
    return seconds if seconds > 0 else None


# {"責務":{"estimate_wait_seconds":"直近の 1 反復の秒数と待ちの件数から、待ちの秒数（推定）を返す"},
#  "処理":["件数が 0 なら 0 秒を返す（待つ人がいない）","件数を検査し、負や整数でない時は誤りにする","速度が None（記録が無い）なら None を返す（推定しない）","件数 × 1 反復の秒数を返す"],
#  "引数":{"seconds_per_iter":"直近の 1 反復あたりの秒数（無ければ None）","waiting_count":"待ちの件数（0 以上の整数）"},
#  "戻り値":{"seconds":"推定の待ちの秒数（float）、または None（速度の記録が無い時）"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"件数が 0 以上の整数でない時、または速度が正の有限の数でない時"}}
def estimate_wait_seconds(seconds_per_iter, waiting_count):
    if isinstance(waiting_count, bool) or not isinstance(waiting_count, int) or waiting_count < 0:
        raise ValueError("待ちの件数は 0 以上の整数にしてください")
    if waiting_count == 0:
        return 0.0  # 待つ人がいなければ待ち時間は 0 秒
    if seconds_per_iter is None:
        return None  # 速度の記録が無いので推定しない（一覧は「不明」のまま）
    if isinstance(seconds_per_iter, bool) or not isinstance(seconds_per_iter, (int, float)):
        raise ValueError("1 反復の秒数は数にしてください")
    if not math.isfinite(seconds_per_iter) or seconds_per_iter <= 0:
        raise ValueError("1 反復の秒数は正の有限の数にしてください")
    return float(seconds_per_iter) * waiting_count
