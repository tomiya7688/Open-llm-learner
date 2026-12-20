# 社内資料の検索を、処理の部品（オペレーション）として呼び出す入口。
# 入力の辞書から docs と query を取り出し、doc_search.search の結果を返す。

import doc_search

# このオペレーションの名前（呼び出し元が識別するための値）
OP_NAME = "utility_doc_search_op"


# {"責務": "params から docs と query を取り出し、doc_search.search の結果を results として返す", "処理": "params の形を検査する。必須キー docs と query の有無を確かめる。doc_search.search(docs, query) を呼び、その戻り値を results に入れて返す", "引数": "params: docs（{name, text} の一覧）と query（検索語）を持つ辞書。辞書を書き換えない", "戻り値": "{\"results\": 一致した行の一覧}（doc_search.search の戻り値そのもの）", "フィールド": "なし", "副作用": "なし（params を書き換えない）", "エラー": "params が辞書でなければ TypeError。docs または query が無ければ ValueError。docs・query の形が不正なら doc_search.search が TypeError・ValueError を送出する", "補足": "検索の本体は doc_search.search にある。ここでは入出力の形を整えるだけで、検索の規則は持たない"}
def run(params: dict) -> dict:
    # 入力は辞書でなければ受け付けない
    if not isinstance(params, dict):
        raise TypeError("params は辞書（dict）である必要があります")
    # 必須キー docs と query が両方そろっているかを確かめる
    for key in ("docs", "query"):
        if key not in params:
            raise ValueError(f"必須キー {key} がありません")
    # 元の辞書を書き換えず、検索の結果だけを新しい辞書で返す
    results = doc_search.search(params["docs"], params["query"])
    return {"results": results}
