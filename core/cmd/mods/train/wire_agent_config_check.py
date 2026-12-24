# エージェント設定の要求（build_config_run_request）を、操作の規格（dict の params を受けて dict を返す）に合わせて包む薄い層（utility_agent_config_op）。
# {"責務":{"module":"agent_config_view.build_config_run_request の結果を、操作の入出力の形（params の dict から config_root と rel_path を受け、要求の dict を返す）に包む"},
#  "処理":["params が dict でなければ TypeError にする","config_root と rel_path が文字列でなければ TypeError にする","build_config_run_request(config_root, rel_path) の結果をそのまま返す（パスの検査は agent_config_view 側に任せる）"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"params が dict でない時、または config_root・rel_path が文字列でない時","ValueError":"パスが絶対パス・.. ・NUL を含む・設定フォルダの外を指す時（agent_config_view が出す）"}}
from agent_config_view import build_config_run_request

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_agent_config_op"


# {"責務":"params の型を確かめ、設定フォルダの中の設定ファイルを指す要求を返す","処理":["params が dict でなければ TypeError","config_root が文字列でなければ TypeError","rel_path が文字列でなければ TypeError","build_config_run_request に渡し、その結果をそのまま返す"],"引数":{"params":"config_root（絶対パスの文字列）と rel_path（設定フォルダからの相対パスの文字列）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{config: 設定ファイルの絶対パス}（build_config_run_request の結果）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時、または config_root・rel_path が文字列でない時","ValueError":"パスの検査に失敗した時（agent_config_view が出す）"}}
def run(params: dict) -> dict:
    # 型の誤りは検査の前に TypeError にする。パスの中身の検査は agent_config_view に任せる
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)
    config_root = params.get("config_root")
    rel_path = params.get("rel_path")
    if not isinstance(config_root, str):
        raise TypeError("config_root は文字列にしてください: %s" % type(config_root).__name__)
    if not isinstance(rel_path, str):
        raise TypeError("rel_path は文字列にしてください: %s" % type(rel_path).__name__)
    # 要求の辞書をそのまま返す（検査の結果は agent_config_view の規則のまま）
    return build_config_run_request(config_root, rel_path)
