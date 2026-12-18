# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 12/18 の最後の部分の記録 f（23:59 伸縮ガラスクリーナー 主・sabu 11,000→8,000）と、
2026-12-19 の全体スナップショット（＝12/18 の最終の日予算）と、2026-12-19a（00:08 伸縮ガラスクリーナー sabu 3 を 4,000円で作成）を足す。
もと＝2026-12-18（全体・51行）に 12/18 の部分の記録 a〜f を当てる。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1219_raw.json・12/19 00:0x 直読）と同じ
②変更履歴（ic1219/sabu3/meta_history_1218utc_0019_raw.json＝UTC 12/18＝12/18 09:00〜12/19 00:19 JST）の予算の変更と作成
③data_query の日予算（budgets_1219_raw.json・12/19 00:0x）とも同じ（sabu 3 の作成より前の取得）
④直読（ic1219/sabu3/direct_glass_sabu3_0019_raw.json）で sabu 3 は 4,000・ENABLED"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] in ('2026-12-18f', '2026-12-19', '2026-12-19a') for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-18')
assert len(state) == 51, len(state)
for lab in ('2026-12-18a', '2026-12-18b', '2026-12-18c', '2026-12-18d', '2026-12-18e'):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
h = json.load(open(D + '../ic1219/sabu3/meta_history_1218utc_0019_raw.json'))['data']['data']['results']['platform_change_list']
cut = [(x['timestamp'], x['campaign_name'], x['change_values']['old_value']['old_value'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'UPDATE_AD_SET_BUDGET' and x['timestamp'] >= '2026-12-18T14:50']
assert sorted(cut) == [('2026-12-18T14:59:15+0000', '伸縮ガラスクリーナー sabu', 11000, 8000), ('2026-12-18T14:59:22+0000', '伸縮ガラスクリーナー', 11000, 8000)], cut
F_ROWS = [(('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), 8000), (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'), 8000)]
for k, v in F_ROWS:
    assert k in state and state[k] == 11000, (k, state.get(k)); state[k] = v
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1219_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
bq = json.load(open(D + 'budgets_1219_raw.json'))['data']['data'].split('\n')[1:]
for l in bq:
    p = l.strip().split(',')
    if p[2] == 'ACTIVE': assert state[(REN.get(p[0], p[0]) if (REN.get(p[0], p[0]), p[1]) in state else p[0], p[1])] == int(p[3]), p
cr = [x for x in h if x['operation'] == 'CREATE_AD_SET' and x['timestamp'] >= '2026-12-18T15:00']
assert [(x['campaign_name'], x['change_values']['new_value']['new_value']) for x in cr] == [('伸縮ガラスクリーナー sabu 3', 4000)], cr
dr = json.load(open(D + '../ic1219/sabu3/direct_glass_sabu3_0019_raw.json'))['data']['data']['results'][0]['ad_groups'][0]
assert dr['name'] == '伸縮ガラスクリーナー sabu 3' and dr['daily_budget'] == 4000 and dr['status'] == 'ENABLED', dr['name']
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    [w.writerow(['2026-12-18f', k[0], k[1], v]) for k, v in F_ROWS]
    [w.writerow(['2026-12-19', k[0], k[1], v]) for k, v in state.items()]
    w.writerow(['2026-12-19a', '伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu 3', 4000])
tot = sum(state.values())
print('2026-12-19', len(state), '行・合計', tot, '・配信中', len(enabled), 'キャンペーン ／ 2026-12-19a 伸縮ガラスクリーナー sabu 3 4,000 → 合計', tot + 4000)
for k, v in state.items():
    if v: print('  ', k, v)
