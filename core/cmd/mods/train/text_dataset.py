# フォルダ内の文書（txt・md）から学習データの区間を作る（U3901）。文書ごとに上限字数で区切り、隣の区間と overlap 字を重ねる。
# {"責務":{"text_dataset":"文書の本文を上限字数の区間に分け、出典と番号を付けた学習データの列にする"},
#  "副作用":{"ファイル":"なし（呼び出し元が本文を渡す）"},"エラー":{"ValueError":"引数の型や範囲が不正な時"}}


# 整数の引数を検査する。bool は整数として扱わない。
# {"責務":{"_check_int":"引数が int（bool を除く）で、下限以上であることを確かめる"},
#  "処理":["型が int でない、または bool なら ValueError にする","下限未満なら ValueError にする"],
#  "引数":{"name":"引数名（エラー文に使う）","value":"検査する値","minimum":"許す最小値（int）"},
#  "戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"型が違う時、または最小値未満の時"}}
def _check_int(name, value, minimum):
    # bool は int のサブクラスなので、先に外す
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は int にしてください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上にしてください")


# 1つの文書を上限字数の区間にして result へ足す。隣り合う区間は overlap 字ぶん重なる。
# {"責務":{"_chunk_one":"1つの本文を、上限字数の区間の列に分ける"},
#  "処理":["本文が空なら何も足さない","先頭から上限字数ぶんを1区間にする","末尾に届いたら終える。届かなければ上限字数から overlap を引いた分だけ進める"],
#  "引数":{"name":"出典の名前（str）","text":"本文（str）","max_chars":"区間の上限字数（int, 1 以上）","overlap":"重ねる字数（int, 0 以上・max_chars 未満）","result":"区間を足す先の列（list of dict）"},
#  "戻り値":[],"副作用":{"result":"区間の dict を末尾に足す"},"エラー":[]}
def _chunk_one(name, text, max_chars, overlap, result):
    # 進み幅は1以上になる（overlap < max_chars のため）ので、必ず終わる
    step = max_chars - overlap
    start = 0
    index = 0
    while start < len(text):
        piece = text[start:start + max_chars]
        result.append({"source": name, "index": index, "text": piece})
        index += 1
        # 末尾まで届いたら、重ねるだけの余分な区間は作らない
        if start + max_chars >= len(text):
            break
        start += step


# 文書の列を、出典と番号を付けた上限字数の区間の列にする。空の本文は区間を作らない。
# {"責務":{"chunks_from_files":"文書の列を、overlap 字ずつ重ねた上限字数の区間の列にする"},
#  "処理":["max_chars と overlap を検査する（overlap は max_chars 未満）","files が list か、各要素の name と text を検査する","文書ごとに _chunk_one で区間を作り、出典と番号を付ける"],
#  "引数":{"files":"文書の列（list of {\"name\": str, \"text\": str}）","max_chars":"区間の上限字数（int, 既定 2000）","overlap":"隣と重ねる字数（int, 既定 200）"},
#  "戻り値":{"chunks":"区間の列（list of {\"source\": str, \"index\": int, \"text\": str}）。index は文書ごとに 0 から数える"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"max_chars・overlap が不正、overlap >= max_chars、files が list でない、name が空、text が str でない時"}}
def chunks_from_files(files, max_chars=2000, overlap=200):
    _check_int("max_chars", max_chars, 1)
    _check_int("overlap", overlap, 0)
    if overlap >= max_chars:
        raise ValueError("overlap は max_chars より小さくしてください")
    if not isinstance(files, list):
        raise ValueError("files は list にしてください")

    result = []
    for f in files:
        if not isinstance(f, dict):
            raise ValueError("files の要素は dict にしてください")
        name = f.get("name")
        text = f.get("text")
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("name は空でない str にしてください")
        if not isinstance(text, str):
            raise ValueError("text は str にしてください")
        _chunk_one(name, text, max_chars, overlap, result)
    return result
