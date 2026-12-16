# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-17 の全体スナップショットを足す（12/17 00時台）。
もと＝2026-12-16（全体・47行）に、12/16 の部分の記録 a・b（00:21〜00:33 の予算の変更）・c（16:19 健康サンダルv2 8,000）・d（22:38 静電気ペット毛取りグローブ 8,000）を重ねたもの。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1217_raw.json・12/17 00:1x 直読）と同じ
②変更履歴（meta_history_1216utc_0010_raw.json＝UTC 12/16〜＝12/16 09:00〜12/17 00:10 JST）: 予算の変更なし・作成は 健康サンダルv2（16:19・16:31 オン）と 静電気ペット毛取りグローブ（22:38）だけ
③data_query の日予算（budgets_1217_raw.json）とも同じ"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-17'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])   # 前の日と同じ名前の対応表をそのまま使う
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-16')
assert len(state) == 47, len(state)
for lab in ('2026-12-16a', '2026-12-16b', '2026-12-16c', '2026-12-16d'):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1217_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
h = json.load(open(D + 'meta_history_1216utc_0010_raw.json'))['data']['data']['results']['platform_change_list']
BUD = [x for x in h if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP', 'UPDATE_CAMPAIGN_RUN_STATUS', 'UPDATE_AD_SET_RUN_STATUS')]
assert [(x['timestamp'], x['operation']) for x in BUD] == [('2026-12-16T13:39:09+0000', 'UPDATE_AD_SET_RUN_STATUS'), ('2026-12-16T13:38:52+0000', 'CREATE_AD_SET'), ('2026-12-16T13:38:52+0000', 'CREATE_CAMPAIGN_GROUP'), ('2026-12-16T07:31:19+0000', 'UPDATE_CAMPAIGN_RUN_STATUS'), ('2026-12-16T07:19:23+0000', 'UPDATE_AD_SET_RUN_STATUS'), ('2026-12-16T07:19:05+0000', 'CREATE_AD_SET'), ('2026-12-16T07:19:05+0000', 'CREATE_CAMPAIGN_GROUP')], BUD
bq = json.load(open(D + 'budgets_1217_raw.json'))['data']['data'].split('\n')[1:]
for l in bq:
    p = l.strip().split(',')
    if p[2] == 'ACTIVE': assert state[(REN.get(p[0], p[0]) if (REN.get(p[0], p[0]), p[1]) in state else p[0], p[1])] == int(p[3]), p
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・最後の変更', max(x['timestamp'] for x in BUD))
for k, v in state.items():
    if v: print('  ', k, v)
