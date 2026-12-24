# エージェント設定（設定ファイル）の実行を、画面から頼むための要求を作る純粋な関数（A101）。
# {"責務":{"module":"利用者が選んだ設定ファイルの相対パスを検査し、agent_config_run（op）の要求の辞書にする。実行はしない"},
#  "処理":["設定フォルダの外・絶対パス・.. を含む相対パスを拒否する","realpath で、解決後の場所も設定フォルダの中にあることを確かめる","要求 {config, log} の辞書を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"読みも書きもしない（ファイルの存在は確かめない）"},
#  "補足":["agent_run は設定の辞書を受けるため、設定ファイルのパスを渡す agent_config_run とは別の op。既存の agent_run 経路では置き換えられない"]}
import os


# {"責務":{"build_config_run_request":"設定フォルダの中の設定ファイルを指す agent_config_run の要求を作る（A101）"},
#  "処理":["config_root と rel_path が空でない文字列か確かめる","rel_path が絶対パス・NUL 文字・.. の成分を含めば拒否する","config_root 基準で結合し、realpath が config_root の realpath の中にあるか確かめる","log が与えられた時は同じ規則で検査し、要求に入れる"],
#  "引数":{"config_root":"利用者のエージェント設定フォルダ（絶対パス）","rel_path":"設定フォルダからの設定ファイルの相対パス（例 runs/night.json）","log_rel_path":"行動の記録の相対パス（省略可。None なら記録を書かない）"},
#  "戻り値":{"req":"{config: 設定ファイルの絶対パス} に、log があれば log（絶対パス）を加えた辞書"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"設定フォルダが空・絶対パスでない、相対パスが空・絶対パス・.. を含む・設定フォルダの外へ出る時"}}
def build_config_run_request(config_root, rel_path, log_rel_path=None):
    # 設定フォルダの中の設定ファイルを指す要求を作る。検査は一つの関数で行い、外のパスを通さない。
    if not isinstance(config_root, str) or not config_root or not os.path.isabs(config_root):
        raise ValueError("config_root は絶対パスの空でない文字列にしてください")
    req = {"config": _inside(config_root, rel_path, "config")}
    if log_rel_path is not None:
        req["log"] = _inside(config_root, log_rel_path, "log")
    return req


# {"責務":{"_inside":"相対パスを設定フォルダの中の絶対パスにする。外へ出るパスは拒否する"},
#  "処理":["空でない文字列か、NUL を含まないか確かめる","絶対パス・.. の成分を拒否する","結合した絶対パスの realpath が設定フォルダの realpath の下にあるか確かめる"],
#  "引数":{"config_root":"設定フォルダの絶対パス","rel_path":"相対パス","label":"エラーの文に出す鍵の名前"},
#  "戻り値":{"path":"設定フォルダの中の絶対パス（正規化済み）"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"相対パスの形が不正、または設定フォルダの外を指す時"}}
def _inside(config_root, rel_path, label):
    if not isinstance(rel_path, str) or not rel_path.strip() or "\x00" in rel_path:
        raise ValueError(f"{label} は空でない相対パスの文字列にしてください")
    if os.path.isabs(rel_path) or rel_path.startswith(("/", "\\")):
        raise ValueError(f"{label} は設定フォルダからの相対パスにしてください（絶対パスは不可）")
    parts = rel_path.replace("\\", "/").split("/")
    if ".." in parts:
        raise ValueError(f"{label} に .. は使えません")
    root = os.path.realpath(config_root)
    target = os.path.realpath(os.path.join(root, rel_path))
    # 解決後（シンボリックリンク込み）も設定フォルダの中にあることを確かめる
    if os.path.commonpath([root, target]) != root or target == root:
        raise ValueError(f"{label} は設定フォルダの外を指せません")
    return os.path.normpath(os.path.join(config_root, rel_path))
