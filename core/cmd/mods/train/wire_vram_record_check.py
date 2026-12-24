# GPU の退避記録（vram_eviction_record）を、操作の規格（dict で受けて dict で返す）に合わせて包む薄い層（utility_vram_record_op）。
# 「summarize」は記録列の件数と末尾の記録を返し、「plan」は退避計画を求めて記録を一件追加する。GPU・プロセス・メモリには触れない。
# {"責務":{"module":"vram_eviction_record の記録の読み出し（_load_records）と記録の追加（record_eviction_plan）を、action で振り分ける dict の入出力にする"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","action（summarize か plan）と state_path（空でない str）を検査する","plan の時は blocks・need_mb・requester を取り出して検査する","action に応じて読み出しまたは記録の追加を行い、結果を dict で返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）","params":"action・state_path を持つ dict。plan の時は blocks・need_mb・requester も持つ"},
#  "戻り値":{"型":"dict","内容":"summarize は {action, count, shortage_count, last}、plan は {action, record}"},
#  "副作用":{"ファイル":"plan の時だけ state_path に記録を追加して原子的に置き換える。summarize は読むだけ","通信":"なし"},
#  "エラー":{"TypeError":"params が dict でない時","ValueError":"action が不明、state_path が不正、plan の必須キーが無い時、または記録の処理が不正な入力を拒んだ時"}}
import os
import re

import vram_eviction_record

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_vram_record_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 受け付ける action の一覧
_ACTIONS = ("summarize", "plan")

# 記録ファイルを置く固定の場所。呼び出し側からは場所を選ばせず、名前だけを受け付ける
_STATE_ROOT = os.path.join(os.path.expanduser("~"), ".text-eater", "vram")
_STATE_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")


# {"責務":"記録ファイルの名前を固定の場所の中のパスに変える","処理":["名前が英数字・_・.・- だけの 1〜64 文字か確かめる","'..' を含む名前を拒否する","固定の場所と結合して返す"],"引数":{"name":"記録ファイルの名前（str）"},"戻り値":"固定の場所の中の絶対パス（str）","副作用":"なし","エラー":{"ValueError":"名前が規格に合わない時"},"補足":"パスの区切りや '..' を許すと、サーバーが書ける任意の場所に記録を書けてしまうため、名前だけに限る"}
def _state_file(name: str) -> str:
    if not _STATE_NAME_RE.match(name) or ".." in name:
        raise ValueError("state_path は英数字・_・.・- だけの名前（1〜64 文字）にしてください")
    return os.path.join(_STATE_ROOT, name)


# {"責務":"params から action と state_path を取り出し、型と値を検査する","処理":["action が無い、または summarize・plan 以外なら ValueError","state_path が無い、または空でない str でなければ ValueError"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"tuple","内容":"(action, state_path)"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"action が不明、または state_path が不正な時"}}
def _read_common(params: dict):
    # 操作の種類は決まった文字列だけを受け付ける
    if "action" not in params:
        raise ValueError("必須のキーがありません: action")
    action = params["action"]
    if action not in _ACTIONS:
        raise ValueError("action は summarize か plan にしてください")

    # 記録の場所は空でない文字列で指定する
    if "state_path" not in params:
        raise ValueError("必須のキーがありません: state_path")
    state_path = params["state_path"]
    if not isinstance(state_path, str) or state_path == "":
        raise ValueError("state_path は空でない文字列にしてください")
    return action, _state_file(state_path)


# {"責務":"plan の時に必要な blocks・need_mb・requester を取り出し、存在と requester の型を検査する","処理":["blocks・need_mb・requester のどれかが無ければ ValueError","requester が空でない str でなければ ValueError","blocks と need_mb の型と値は vram_eviction_plan の検査に任せる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"tuple","内容":"(blocks, need_mb, requester)"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須のキーが無い時、または requester が空でない文字列でない時"}}
def _read_plan_args(params: dict):
    for key in ("blocks", "need_mb", "requester"):
        if key not in params:
            raise ValueError("必須のキーがありません: %s" % key)
    requester = params["requester"]
    if not isinstance(requester, str) or requester == "":
        raise ValueError("requester は空でない文字列にしてください")
    return params["blocks"], params["need_mb"], requester


# {"責務":"記録列の件数・足りなかった件数・末尾の記録を、画面に出せる dict にまとめる","処理":["記録列の件数を数える","enough が False の記録の件数を数える","末尾の記録（無ければ None）を取り出す"],"引数":{"records":"記録の list（読むだけで変更しない）"},"戻り値":{"型":"dict","内容":"{count, shortage_count, last}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"例外は投げない（記録は呼び出し側で list と確かめてある）"}}
def _summarize_records(records: list) -> dict:
    # 退避しきれなかった記録（enough が False）の件数
    shortage = sum(1 for record in records if isinstance(record, dict) and record.get("enough") is False)
    return {
        "count": len(records),
        "shortage_count": shortage,
        "last": records[-1] if records else None,
    }


# {"責務":"utility_vram_record_op の本体。action に応じて退避記録を読み出すか、退避計画を求めて記録する","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_read_common で action と state_path を検査する","summarize は記録列を読み、件数などを返す","plan は _read_plan_args で引数を取り出し、record_eviction_plan で記録を一件追加する"],"引数":{"params":"action（summarize か plan）と state_path を持つ dict。plan の時は blocks・need_mb・requester も持つ。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"summarize は {action, count, shortage_count, last}、plan は {action, record}"},"副作用":{"ファイル":"plan の時だけ state_path に記録を追加する","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、値の型や範囲が合わない時、または記録の処理が不正な入力を拒んだ時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（その場合は action が無いので ValueError になる）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    action, state_path = _read_common(params)

    if action == "summarize":
        # 記録の列を読むだけで、件数と末尾の記録を返す
        records = vram_eviction_record._load_records(state_path)
        summary = _summarize_records(records)
        return {"action": action, **summary}

    # plan: 退避計画を求め、記録を一件追加する（実際の退避は行わない）
    blocks, need_mb, requester = _read_plan_args(params)
    record = vram_eviction_record.record_eviction_plan(state_path, blocks, need_mb, requester)
    return {"action": action, "record": record}
