# Neo の保存時の署名と現在の署名を比べ、学習を再開してよいか判定する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 署名は ";" で区切り、各部分を最初の "=" で「キー」と「値」に分ける
# 判断: キーか値が空の部分、"=" が無い部分、同じキーが 2 回出る署名は解析できないとして ValueError にする
# 判断: 片方にしかないキーも違うキーとして数える
# 判断: 違うキーは、保存された署名の並び順に、そのあと現在だけにあるキーの順で reason に入れる

# {"責務":{"_parse_signature":"署名文字列を「キーから値への辞書」に解析する"},
#  "処理":["文字列が空でないか確かめる","; で区切り、各部分に = があるか確かめる","最初の = でキーと値に分け、どちらも空でないか確かめる","同じキーが 2 回出ないか確かめる","キーと値の辞書を返す"],
#  "引数":{"text":"解析する署名文字列","label":"エラー文に出す引数名（saved か current）"},
#  "戻り値":{"parsed":"キーから値への辞書（署名の並び順を保つ）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"text が文字列でない時","ValueError":"空、= が無い、キーか値が空、キーが重複する時"},
#  "補足":["値の中の = は解析の対象で、最初の = だけで分ける"]}
def _parse_signature(text: str, label: str) -> dict:
    # 文字列でなければ解析できない
    if not isinstance(text, str):
        raise TypeError(label + " は文字列で指定してください")
    if text == "":
        raise ValueError(label + " の署名が空です")

    parsed = {}
    for part in text.split(";"):
        # = が無い部分は キー=値 の形になっていない
        if "=" not in part:
            raise ValueError(label + " の署名に = がない部分があります: " + part)
        key, value = part.split("=", 1)
        if key == "" or value == "":
            raise ValueError(label + " の署名にキーか値が空の部分があります: " + part)
        # 同じキーが 2 回出ると、どちらの値が正しいか決められない
        if key in parsed:
            raise ValueError(label + " の署名にキーが重複しています: " + key)
        parsed[key] = value
    return parsed


# {"責務":{"can_resume":"保存された署名と現在の署名を比べ、同じなら再開を許可し、違えば違うキーを理由に入れる"},
#  "処理":["saved と current が文字列か確かめ、両方を解析する","両方のキーを、保存された順に並べて集める","キーごとに値を比べ、違うキー（片方だけにあるキーを含む）を集める","違うキーが無ければ ok True の結果を返す","違うキーがあれば ok False と、違うキー名を入れた理由を返す"],
#  "引数":{"saved":"保存された時の署名（neo_signature の形式）","current":"今の署名（neo_signature の形式）"},
#  "戻り値":{"ok":"再開してよいか（bool）","reason":"判定の理由の文（再開できます、または違うキー名を含む文）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"saved か current が文字列でない時","ValueError":"どちらかが解析できない文字列の時（空、= が無い、キーか値が空、キーの重複）"},
#  "補足":["同じ署名でも、キーの並び順が違えば ok True とする（値の比較だけを見る）"]}
def can_resume(saved: str, current: str) -> dict:
    # 両方の署名を解析する（不正なら ValueError か TypeError）
    saved_map = _parse_signature(saved, "saved")
    current_map = _parse_signature(current, "current")

    # 保存された順に並べ、その後に現在だけにあるキーを足す
    all_keys = list(saved_map.keys())
    for key in current_map:
        if key not in saved_map:
            all_keys.append(key)

    # 値が違うキー、または片方にしかないキーを集める（None は「無い」を表す）
    differing = []
    for key in all_keys:
        if saved_map.get(key) != current_map.get(key):
            differing.append(key)

    # 違うキーが無ければ再開できる
    if not differing:
        return {"ok": True, "reason": "署名が一致したので再開できます"}

    # 違うキー名をすべて理由に入れる
    return {
        "ok": False,
        "reason": "署名が違うため再開できません。違うキー: " + ", ".join(differing),
    }
