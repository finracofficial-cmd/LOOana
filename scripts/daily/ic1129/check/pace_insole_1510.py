# -*- coding: utf-8 -*-
"""11/29 15:10 の再確認（14:0x に予定を入れた分）: 快適マジックインソール v3 が、13:35〜13:37 の再審査のあとも配信されているか。
入力: meta_hourly_insole_1129_1510_raw.json（今日の時間別・15:10 の取得）・meta_hourly_insole_1122_1129_1401_raw.json（11/22〜28 の時間別）・meta_history_1129utc_1510_raw.json・data/budget-snapshots.csv"""
import json, os, csv, collections, datetime
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
JST = datetime.timezone(datetime.timedelta(hours=9))
out = []
def P(s=''): print(s); out.append(s)
def rows(f):
    r = []
    for l in json.load(open(D0 + f))['data']['data'].split('\n')[1:]:
        l = l.strip()
        if l: r.append(next(csv.reader([l])))
    return r
T = {int(r[0][:2]): (int(r[6]), int(r[7]), int(r[8]) if r[8] not in ('', 'null') else 0) for r in rows('meta_hourly_insole_1129_1510_raw.json')}
ST = {(r[4], r[5]) for r in rows('meta_hourly_insole_1129_1510_raw.json')}
C = collections.defaultdict(dict)
for r in rows('meta_hourly_insole_1122_1129_1401_raw.json'):
    if r[0] != '2026-11-29': C[r[0]][int(r[1][:2])] = int(r[3])
B = {}
for r in csv.reader(open('data/budget-snapshots.csv', newline='')):
    if r and r[1] == '快適マジックインソール' and r[2] == '快適マジックインソール v3': B[r[0]] = int(r[3])
d3 = ['2026-11-26', '2026-11-27', '2026-11-28']; d7 = sorted(C)
assert B['2026-11-26a'] == B['2026-11-27'] == B['2026-11-28'] == B['2026-11-29'] == 12000 and len(d7) == 7
P("■ 快適マジックインソール v3 広告A・今日の時間別（15:10 の取得）")
P('  ' + '・'.join(f"{h}時 {T[h][0]:,}円" for h in sorted(T)))
P(f"  広告の状態・審査の指摘: {ST}")
for h in (13, 14):
    p3 = [C[d][h] for d in d3]; p7 = [C[d][h] for d in d7]
    P(f"  {h}時台: 今日 {T[h][0]:,}円・表示 {T[h][1]}・クリック {T[h][2]}／日予算が同じ 11/26〜28 は {min(p3):,}〜{max(p3):,}円・11/22〜28 の7日は {min(p7):,}〜{max(p7):,}円 → {'範囲の中' if min(p3) <= T[h][0] <= max(p3) else ('7日の範囲の中' if min(p7) <= T[h][0] <= max(p7) else '7日の範囲より下' if T[h][0] < min(p7) else '7日の範囲より上')}")
s = sum(T[h][0] for h in range(15)); p = [sum(C[d][h] for h in range(15)) for d in d3]
P(f"  0〜14時台の合計: 今日 {s:,}円（日予算 12,000 の {s / 12000:.0%}）／11/26〜28 は {min(p):,}〜{max(p):,}円（{min(p) / 12000:.0%}〜{max(p) / 12000:.0%}）→ {'範囲の中' if min(p) <= s <= max(p) else '範囲の外'}")
P(f"  15時台は 15:10 までに {T[15][0]}円・表示 {T[15][1]}（途中）")
assert T[14][0] > 0 and T[15][1] > 0
H = json.load(open(D0 + 'meta_history_1129utc_1510_raw.json'))['data']['data']['results']['platform_change_list']
last = max(datetime.datetime.fromisoformat(r['timestamp'].replace('+0000', '+00:00')).astimezone(JST) for r in H)
P(f"\n■ 変更履歴（UTC 11/29・15:10 の取得）: {len(H)}件・いちばん新しい記録 {last.strftime('%H:%M')}（13:37 の承認）。それより後の記録は 0件")
assert len(H) == 4 and last.strftime('%H:%M') == '13:37'
P("\n■ まとめ: 再審査のあとも配信は続いている（14時台は 11/26〜28 の範囲の上の端・15時台も表示あり）。13時台だけ、前の7日の同じ時間より少ない。再審査（13:35〜13:37）と「準備中」がこの1時間に入っているが、少なかった理由がそれかどうかは時間別の数字からは分けられない")
open(D0 + 'pace_insole_1510.txt', 'w').write('\n'.join(out) + '\n')
