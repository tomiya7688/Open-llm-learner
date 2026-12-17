# 判断: 秒は UNIX 秒（UTC）の int とし、0 以上のみ受け付ける。負の値と表せない範囲は ValueError、bool と float は TypeError とする。
# 表示は分まで（秒は出さない）。タイムゾーンは常に UTC で、ローカル時刻は使わない。
from datetime import datetime, timedelta, timezone

# UNIX エポック（1970-01-01 00:00:00 UTC）。タイムゾーンを明示して加算の基準にする
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
# 表示の書式と末尾の時刻帯名。UTC を文字で残し、どの時刻帯か読み手が取り違えないようにする
FORMAT = "%Y-%m-%d %H:%M"
ZONE_LABEL = " UTC"


# {"責務": "UNIX 秒を UTC の表示用日時文字列にする", "処理": "型と範囲を検査し、エポックに秒を加えて「YYYY-MM-DD HH:MM UTC」の形に整える", "引数": {"seconds": "UNIX 秒（UTC）の int。0 以上"}, "戻り値": "例: 2026-12-17 09:05 UTC の形の文字列（秒は表示しない）", "エラー": {"TypeError": "seconds が int でない（bool を含む）", "ValueError": "seconds が負、または datetime で表せない範囲"}}
def timestamp_text(seconds: int) -> str:
    # 型を先に確認する。bool は int の一種だが、時刻の秒として意味が無いので拒否する
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 1970 年より前は仕様外なので拒否する。負の秒を表示すると書式が崩れるため
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # utcfromtimestamp は使わず、タイムゾーン付きのエポックに加算して UTC を明示する
    try:
        moment = EPOCH + timedelta(seconds=seconds)
    except OverflowError as exc:
        # 大きすぎる値は datetime の上限を超える。内部の例外名ではなく、入力の範囲外として伝える
        raise ValueError("seconds は表示できる範囲を超えています") from exc
    # 書式化して UTC の表示を付ける
    return _format_utc(moment)


# 内部用: 分まで表示する書式にし、時刻帯名を付ける
def _format_utc(moment: datetime) -> str:
    # 秒は仕様の表示に含めないので、strftime の書式で分までに切る
    return moment.strftime(FORMAT) + ZONE_LABEL
