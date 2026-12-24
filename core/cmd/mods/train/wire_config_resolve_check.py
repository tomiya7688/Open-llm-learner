# 設定の解決（config_resolve）を、操作の入出力の形（dict で受けて dict で返す）に合わせて包む薄い層（N311）。
# {"責務":{"module":"resolve_config を呼び、解決後の設定と既定値から変わった項目の一覧を返す。学習の状態には触れない"},
#  "処理":["params が dict でなければ TypeError にする","defaults が dict でなければ TypeError にする","override が None でも dict でもなければ TypeError にする","resolve_config で解決し、既定値と違う値のキーを集める"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"params・defaults が dict でない時、または override が None・dict 以外の時","ValueError":"override に defaults に無いキーがある時（config_resolve が拒否する）"}}
from config_resolve import resolve_config

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_config_resolve_op"


# {"責務":"params から defaults と override を取り出し、型を確かめる","処理":["params の defaults が dict でなければ TypeError にする","override が None か dict なら通し、それ以外は TypeError にする","override が無ければ None とみなす"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"tuple","内容":"(defaults の dict, override の dict または None)"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"defaults が dict でない時、または override が None・dict 以外の時"}}
def _read_params(params: dict):
    defaults = params.get("defaults")
    # 既定値は設定名の対応表なので dict でなければ読めない
    if not isinstance(defaults, dict):
        raise TypeError("defaults は dict にしてください: %s" % type(defaults).__name__)
    override = params.get("override")
    # 利用者の指定は無い（None）か dict のどちらかに限る
    if override is not None and not isinstance(override, dict):
        raise TypeError("override は dict か null にしてください: %s" % type(override).__name__)
    return defaults, override


# {"責務":"既定値と解決後の値を比べ、値が変わったキーを既定値の並び順で返す","処理":["既定値の各キーについて、解決後の値と比べる","違うキーだけを順に集める"],"引数":{"defaults":"既定値の dict（読むだけ）","resolved":"解決後の dict（読むだけ）"},"戻り値":{"型":"list","内容":"値が既定値と違うキーの一覧（無ければ空）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
def _changed_keys(defaults: dict, resolved: dict) -> list:
    # 既定値のキー順を保ち、解決後と値が違うものだけを残す
    return [key for key in defaults if resolved.get(key) != defaults[key]]


# {"責務":"設定の解決の操作を実行し、解決後の設定と変わった項目の一覧を dict で返す","処理":["params が dict かを確かめ、dict でなければ TypeError にする","_read_params で defaults と override を取り出し、型を確かめる","resolve_config で既定値に利用者の指定を重ねる","_changed_keys で変わった項目を集める","{resolved, changed_keys} の dict を返す"],"引数":{"params":"defaults（dict）と override（dict または null）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"resolved\": 解決後の dict, \"changed_keys\": 既定値と違う値のキーの list}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params・defaults が dict でない時、または override が None・dict 以外の時","ValueError":"override に defaults に無いキーがある時"}}
def run(params: dict) -> dict:
    # dict 以外は、キーを読めないので拒否する
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)
    defaults, override = _read_params(params)
    resolved = resolve_config(defaults, override)
    return {"resolved": resolved, "changed_keys": _changed_keys(defaults, resolved)}
