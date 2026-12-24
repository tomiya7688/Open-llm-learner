# 長い評価の進み具合を job_id ごとに JSON ファイルへ保存し、読み出す小さな保存庫。
# 保存先は呼び出し側が渡すフォルダ（省略時は ./runs/progress）。書き込みは一時ファイルを作ってから置き換える（途中で読まれない）。
import json
import os
import re
import tempfile

import progress_counts

DEFAULT_DIR = os.path.join(".", "runs", "progress")  # 省略時の保存先
_JOB_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,128}$")  # 保存名に使える job_id（パスの区切りを含めない）


# {"責務":"job_id を保存名に使える形か確かめ、保存先のファイルの絶対パスを返す","処理":["job_id が英数字・_・- の 1〜128 文字かを確かめる","保存先フォルダと job_id から「<job_id>.json」のパスを作る"],"引数":{"job_id":"進みを記録する仕事の名前","base_dir":"保存先のフォルダ（None なら DEFAULT_DIR）"},"戻り値":{"型":"str","内容":"保存先ファイルの絶対パス"},"副作用":"なし","エラー":"job_id が文字列でない時は TypeError、空や形が不正な時は ValueError"}
def _path(job_id, base_dir=None):
    if not isinstance(job_id, str):
        raise TypeError("job_id は文字列で指定してください")
    if not _JOB_ID_RE.match(job_id):
        raise ValueError("job_id は英数字・_・- の 1〜128 文字で指定してください")
    folder = base_dir if base_dir is not None else DEFAULT_DIR
    return os.path.abspath(os.path.join(folder, job_id + ".json"))


# {"責務":"保存先のファイルへ dict を JSON として一時ファイル経由で原子的に書く","処理":["保存先フォルダを作る","同じフォルダに一時ファイルを作って JSON を書き、閉じる","os.replace で保存先の名前へ置き換える（途中の状態は読まれない）"],"引数":{"path":"書き込み先の絶対パス","data":"書く dict"},"戻り値":"なし","副作用":{"ファイル":"path を作る・置き換える"},"エラー":"書けない時は OSError（一時ファイルは片付ける）"}
def _write_atomic(path, data):
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".progress-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, path)
    except BaseException:
        # 置き換え前に失敗した一時ファイルは残さない
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


# {"責務":"仕事の進み具合の記録を作る（done は 0、total は全体の件数）","処理":["job_id の形を確かめる","done=0 と total で {done,total} の記録を作る","保存先へ原子的に書く"],"引数":{"job_id":"仕事の名前（英数字・_・-）","total":"全体の件数（0 以上の整数）","base_dir":"省略可。保存先のフォルダ（省略時は ./runs/progress）"},"戻り値":"なし","副作用":{"ファイル":"<保存先>/<job_id>.json を作る（同名があれば上書き）"},"エラー":"job_id・total が不正な時は TypeError か ValueError"}
def start(job_id, total, base_dir=None):
    path = _path(job_id, base_dir)
    # total の検査は progress_counts に任せる（done=0 の時点で整数と範囲を確かめる）
    snap = progress_counts.progress_snapshot(0, total)
    _write_atomic(path, {"done": snap["done"], "total": snap["total"]})


# {"責務":"記録済みの仕事の完了件数を更新する（total は start で書いた値を使う）","処理":["job_id の形を確かめる","保存済みの記録を読み、無ければ ValueError にする","done と total で progress_snapshot を作り、通ったら書き換える"],"引数":{"job_id":"仕事の名前","done":"いまの完了件数（0 以上で total 以下の整数）","base_dir":"省略可。保存先のフォルダ"},"戻り値":"なし","副作用":{"ファイル":"<保存先>/<job_id>.json を書き換える"},"エラー":"記録が無い時は ValueError。done が不正な時も ValueError"}
def update(job_id, done, base_dir=None):
    path = _path(job_id, base_dir)
    current = _read_raw(path)
    if current is None:
        raise ValueError("進みの記録が無いので、先に start を呼んでください")
    snap = progress_counts.progress_snapshot(done, current["total"])
    _write_atomic(path, {"done": snap["done"], "total": snap["total"]})


# {"責務":"保存済みの記録の生の dict を読む（無ければ None）","処理":["保存先の絶対パスを作る","ファイルが無ければ None を返す","JSON を読み、dict でなければ None を返す"],"引数":{"path":"読む保存先の絶対パス"},"戻り値":{"型":"dict または None","内容":"{done,total} の記録"},"副作用":"なし","エラー":"壊れた JSON は None として扱う"}
def _read_raw(path):
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and "done" in data and "total" in data else None


# {"責務":"仕事の進み具合を progress_snapshot の形で読む","処理":["job_id の形を確かめる","記録が無ければ None を返す","done と total から progress_snapshot を作って返す"],"引数":{"job_id":"仕事の名前","base_dir":"省略可。保存先のフォルダ"},"戻り値":{"型":"dict または None","内容":"done・total・fraction。記録が無ければ None"},"副作用":"なし","エラー":"job_id が不正な時は TypeError か ValueError"}
def read(job_id, base_dir=None):
    raw = _read_raw(_path(job_id, base_dir))
    if raw is None:
        return None
    return progress_counts.progress_snapshot(raw["done"], raw["total"])
