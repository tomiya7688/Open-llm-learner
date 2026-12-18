# 判断: 純粋関数。副作用なし。
# {"責務":"検索の範囲の値を表示名に変える","処理":"scope の型を確かめ、all・this_chat・this_folder を対応する表示名にする。他の値は ValueError にする","引数":{"scope":"検索の範囲（str）。all・this_chat・this_folder のいずれか"},"戻り値":"表示名（str）。all は「すべての会話」、this_chat は「この会話」、this_folder は「このフォルダ」","エラー":{"TypeError":"scope が str でない","ValueError":"all・this_chat・this_folder 以外の文字列"}}
def neo_chat_search_scope_label(scope: str) -> str:
    # 型を先に確かめる
    if not isinstance(scope, str):
        raise TypeError("scope は str で指定してください")
    # 範囲の値ごとに表示名を返す
    labels = {
        "all": "すべての会話",
        "this_chat": "この会話",
        "this_folder": "このフォルダ",
    }
    # 範囲に無い値は値エラーにする
    if scope not in labels:
        raise ValueError("scope は all・this_chat・this_folder のいずれかにしてください")
    return labels[scope]
