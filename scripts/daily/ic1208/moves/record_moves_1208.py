# -*- coding: utf-8 -*-
"""12/08 00時台の変更（ユーザー「広告修正したぜ〜」）を、配信中の12キャンペーン全部の直読（00:21〜00:22）と変更履歴（UTC 12/07・00:21 の取得）で確かめて記録する。
変更履歴に予算の行は出ていない（12/04 と同じ取りこぼし）。予算は直読の値を正とする。budget-snapshots.csv に 2026-12-08a（変わった行だけ）を足す"""
import json, os, csv
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../../data/budget-snapshots.csv'
J = lambda f: json.load(open(D + f, encoding='utf-8'))['data']['data']['results']
ads = {}
for f in sorted(x for x in os.listdir(D) if x.startswith('direct_')):
    c = J(f)[0]
    for g in c['ad_groups']:
        if g['status'] == 'ENABLED': ads[(c['name'], g['name'])] = g['daily_budget']
en = [x['name'] for x in J('campaigns_enabled_0021_raw.json')]
assert sorted({k[0] for k in ads}) == sorted(en), (sorted({k[0] for k in ads}), sorted(en))
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '快適マジックインソール v3': '快適マジックインソール'}
prev = {}
for r in csv.DictReader(open(F)):
    if r['snapshot_date'] == '2026-12-08': prev[(r['campaign'], r['adset'])] = int(r['daily_budget'])
now = {(REN.get(c, c), a): v for (c, a), v in ads.items()}
for k in now: assert k in prev, ('記録にない広告セット', k)
ch = {k: (prev[k], v) for k, v in now.items() if prev[k] != v}
off = {k: (v, 0) for k, v in prev.items() if v > 0 and k not in now}
H = json.load(open(D + 'meta_history_1207utc_0021_raw.json'))['data']['data']['results']['platform_change_list']
new = [h for h in H if h['timestamp'] > '2026-12-07T15:00']
assert [(h['operation'], h['campaign_name']) for h in new] == [('UPDATE_CAMPAIGN_RUN_STATUS', '右打ち用グリップトレーナー')], new
L = ['■ 12/08 00時台の変更（配信中の12キャンペーンの直読 00:21〜00:22・変更履歴 UTC 12/07 00:21 の取得）']
LIST = {('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'): 14400, ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'): 14400, ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド２'): 25200, ('快適マジックインソール', '快適マジックインソール v3'): 9600, ('ワイド水切りワイパー', 'ワイド水切りワイパー'): 10400}
for k, (a, b) in sorted(ch.items()):
    L.append(f"  {k[1]}: {a:,} → {b:,}（{b/a-1:+.0%}）｜今朝の一覧 {LIST[k]:,}" if k in LIST else f"  {k[1]}: {a:,} → {b:,}（{b/a-1:+.0%}）｜今朝の一覧にない（12/07 の一覧の 4-2 の値 8,000）")
for k, (a, b) in off.items(): L.append(f"  {k[1]}: {a:,} → 停止（変更履歴 00:19・Ads Manager App for iOS）")
L.append('  一覧のうち クリアビューレインガードフィルム v2 の停止はしていない（8,000 のまま・ENABLED）')
tot = sum(now.values()); L.append(f"  日予算の合計 {sum(v for v in prev.values()):,} → {tot:,}・配信中 {len(en)}キャンペーン")
assert tot == 175000, tot
open(D + 'record_moves_1208.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
assert not any(r['snapshot_date'] == '2026-12-08a' for r in csv.DictReader(open(F)))
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\r\n')
    for k, (a, b) in sorted(ch.items()): w.writerow(['2026-12-08a', k[0], k[1], b])
    for k in off: w.writerow(['2026-12-08a', k[0], k[1], 0])
