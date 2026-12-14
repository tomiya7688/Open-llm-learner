# GeoJSON 文書の要約: 種類ごとの件数・経度と緯度の範囲・プロパティ名の一覧を返す（標準ライブラリの json だけを使う）。
# {"責務":{"geojson_summary":"GeoJSON の文字列を読み、形を確かめてから要約の辞書を作る"},
#  "処理":["JSON として読む（NaN と Infinity は拒否）","FeatureCollection・Feature・ジオメトリのいずれかを確かめる","座標の入れ子の深さを種類ごとに確かめる","件数・範囲・プロパティ名を集計する"],
#  "引数":{"text":"GeoJSON の文字列"},"戻り値":"summarize の辞書","副作用":{}}
import json

# ジオメトリ種類ごとの座標の入れ子の深さ（位置 [経度, 緯度] の並びが 1 段目）。
_GEOMETRY_DEPTH = {
    "Point": 1,
    "MultiPoint": 2,
    "LineString": 2,
    "MultiLineString": 3,
    "Polygon": 3,
    "MultiPolygon": 4,
}


def _reject_constant(name):
    # {"責務":{"_reject_constant":"NaN と Infinity を JSON として拒否する"},"引数":{"name":"読めなかった定数名"},"戻り値":"なし（必ず ValueError）","副作用":{},"エラー":"ValueError"}
    raise ValueError("JSON でない定数です: " + name)


def _is_number(value):
    # {"責務":{"_is_number":"座標の値が数（真偽値を除く）かを判定する"},"引数":{"value":"判定する値"},"戻り値":"数なら True","副作用":{}}
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _collect_positions(coords, depth, out):
    # {"責務":{"_collect_positions":"座標の入れ子を深さに従って辿り、位置を out に追加する"},"処理":["深さ 1 は数が 2 つ以上の並びを位置とする","深さが 2 以上は各要素を再帰で辿る"],"引数":{"coords":"座標の一部","depth":"残りの深さ","out":"位置 (経度, 緯度) を追加する一覧"},"戻り値":"なし","副作用":{"out":"位置を追加する"},"エラー":"形が違えば ValueError"}
    if not isinstance(coords, list):
        raise ValueError("座標は配列である必要があります")
    if depth == 1:
        # 位置は [経度, 緯度] 以上の数の並び。
        if len(coords) < 2 or not all(_is_number(v) for v in coords):
            raise ValueError("位置は 2 つ以上の数の並びである必要があります")
        out.append((coords[0], coords[1]))
        return
    for item in coords:
        _collect_positions(item, depth - 1, out)


def _collect_geometry(geom, counts, positions):
    # {"責務":{"_collect_geometry":"ジオメトリ 1 つを数え、その位置を集める"},"処理":["GeometryCollection は中の各ジオメトリを再帰で数える","種類が未知なら拒否する","座標を種類の深さで辿る"],"引数":{"geom":"ジオメトリの辞書","counts":"種類ごとの件数の辞書","positions":"位置 (経度, 緯度) の一覧"},"戻り値":"なし","副作用":{"counts":"件数を増やす","positions":"位置を追加する"},"エラー":"形が違えば ValueError"}
    if not isinstance(geom, dict):
        raise ValueError("ジオメトリは辞書である必要があります")
    kind = geom.get("type")
    if kind == "GeometryCollection":
        members = geom.get("geometries")
        if not isinstance(members, list):
            raise ValueError("GeometryCollection の geometries は配列である必要があります")
        for member in members:
            _collect_geometry(member, counts, positions)
        return
    if kind not in _GEOMETRY_DEPTH:
        raise ValueError("未知のジオメトリ種類です: %r" % (kind,))
    _collect_positions(geom.get("coordinates"), _GEOMETRY_DEPTH[kind], positions)
    counts[kind] = counts.get(kind, 0) + 1


def _collect_feature(feature, counts, positions, names):
    # {"責務":{"_collect_feature":"Feature 1 つのジオメトリを数え、プロパティ名を集める"},"処理":["type が Feature かを確かめる","geometry が null でなければ数える","properties が辞書ならキー名を集める"],"引数":{"feature":"Feature の辞書","counts":"種類ごとの件数の辞書","positions":"位置の一覧","names":"プロパティ名の集合"},"戻り値":"なし","副作用":{"counts":"件数を増やす","positions":"位置を追加する","names":"プロパティ名を追加する"},"エラー":"形が違えば ValueError"}
    if not isinstance(feature, dict) or feature.get("type") != "Feature":
        raise ValueError("features の要素は Feature である必要があります")
    geom = feature.get("geometry")
    # geometry が null の Feature は件数に入れない。
    if geom is not None:
        _collect_geometry(geom, counts, positions)
    props = feature.get("properties")
    if props is not None:
        if not isinstance(props, dict):
            raise ValueError("properties は辞書または null である必要があります")
        names.update(props.keys())


def _range_of(values):
    # {"責務":{"_range_of":"数の一覧の最小と最大を返す"},"引数":{"values":"数の一覧"},"戻り値":"{min, max}。空なら None","副作用":{}}
    if not values:
        return None
    return {"min": min(values), "max": max(values)}


def summarize(text):
    # {"責務":{"summarize":"GeoJSON の文字列を要約の辞書にする"},"処理":["JSON として読む","トップレベルの type で形を確かめる","件数・範囲・プロパティ名を集計する"],"引数":{"text":"GeoJSON の文字列"},"戻り値":{"counts":"種類ごとの件数","total":"ジオメトリの総数","lon":"経度の {min, max}（位置が無ければ None）","lat":"緯度の {min, max}（位置が無ければ None）","properties":"プロパティ名の昇順の一覧"},"副作用":{},"エラー":"JSON でない・GeoJSON の形でない入力は ValueError"}

    if not isinstance(text, str):
        raise ValueError("入力は文字列である必要があります")
    try:
        data = json.loads(text, parse_constant=_reject_constant)
    except json.JSONDecodeError as exc:
        raise ValueError("JSON として読めません: %s" % exc) from exc
    if not isinstance(data, dict):
        raise ValueError("GeoJSON のトップレベルは辞書である必要があります")

    counts = {}
    positions = []
    names = set()
    kind = data.get("type")
    if kind == "FeatureCollection":
        features = data.get("features")
        if not isinstance(features, list):
            raise ValueError("FeatureCollection の features は配列である必要があります")
        for feature in features:
            _collect_feature(feature, counts, positions, names)
    elif kind == "Feature":
        _collect_feature(data, counts, positions, names)
    elif kind in _GEOMETRY_DEPTH or kind == "GeometryCollection":
        _collect_geometry(data, counts, positions)
    else:
        raise ValueError("GeoJSON の種類が未知です: %r" % (kind,))

    return {
        "counts": dict(sorted(counts.items())),
        "total": sum(counts.values()),
        "lon": _range_of([p[0] for p in positions]),
        "lat": _range_of([p[1] for p in positions]),
        "properties": sorted(names),
    }
