"""学習の保存先（永続フォルダ）を解決する純粋な関数を置く（Z146）。

既存の成果物は消さず、保存先が無い時は既定の場所を使い、無ければ作る。
"""

import os


# {"責務":{"_is_blank":"保存先の指定が空（None・空文字・空白だけ）かを判定する"},"処理":["None なら空とみなす","文字列なら前後の空白を落として空かを見る","それ以外は空としない"],"引数":{"value":"保存先の指定（任意の値）"},"戻り値":"空なら真、そうでなければ偽"}
def _is_blank(value):
    # 文字列の空白だけの指定も既定の場所を使うため、空とみなす
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    return False


# {"責務":{"resolve_run_dir":"学習の保存先を決める。指定が空なら既定の場所を、指定があればその場所を使い、存在しなければ作る"},"処理":["既定の場所が空なら ValueError にする","指定が空なら既定の場所を、そうでなければ指定を対象にする","対象がファイルなら ValueError にする","対象が無ければ親も含めてフォルダを作る（既にあれば何もしない）","作れない時（親がファイルなど）は ValueError にする","絶対パスにして返す"],"引数":{"requested":"利用者が指定した保存先（文字列・None・空文字可）","default_root":"指定が無い時に使う既定の場所（文字列。空は不可）"},"戻り値":"作成済みフォルダの絶対パス（文字列）","副作用":{"ファイル":"対象のフォルダが無ければ作る（既存の中身は消さない）"},"エラー":"既定の場所が空、対象がファイル、または作れない時は ValueError"}
def resolve_run_dir(requested, default_root):
    if _is_blank(default_root) or not isinstance(default_root, str):
        raise ValueError("既定の保存先を指定してください（空にはできません）")
    target = default_root if _is_blank(requested) else requested
    if not isinstance(target, str):
        raise ValueError("保存先は文字列で指定してください")
    path = os.path.abspath(target.strip())
    if os.path.isfile(path):
        raise ValueError(f"保存先がファイルです。フォルダを指定してください: {path}")
    try:
        os.makedirs(path, exist_ok=True)  # 既にあれば何もしない。中身は消さない
    except OSError as exc:  # 親がファイルなど、フォルダを作れない時
        raise ValueError(f"保存先のフォルダを作れません: {path}（{exc}）") from exc
    if not os.path.isdir(path):
        raise ValueError(f"保存先のフォルダを作れません: {path}")
    return path
