# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-18 の全体スナップショットを足す（12/18 00時台）。
もと＝2026-12-17（全体・49行）に、12/17 の部分の記録 a（00:23〜00:27 の予算の変更）・b（10:24 健康サンダルv2 の停止）・c（10:33 静電気ペット毛取りグローブの停止）・d（16:01 ポータブルヒートシーラーv3・19:48 携帯電動シェーバーv3＝8,000 ずつ）を重ねたもの。
確かめ方: ①配信中のキャンペーンの一覧（campaigns_enabled_1218_raw.json・12/18 00:0x 直読）と同じ
②変更履歴（meta_history_1217utc_0010_raw.json＝UTC 12/17〜＝12/17 09:00〜12/18 00:0x JST）: 予算の変更なし・作成2本と停止2本だけ
③data_query の日予算（budgets_1218_raw.json）とも同じ"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-18'
src = open(D + '../o1213/snap_1214.py', encoding='utf-8').read(); REN = eval(src.split('REN = ', 1)[1].split('\n', 1)[0])   # 前の日と同じ名前の対応表をそのまま使う
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-17')
assert len(state) == 49, len(state)
for lab in ('2026-12-17a', '2026-12-17b', '2026-12-17c', '2026-12-17d'):
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1218_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
h = json.load(open(D + 'meta_history_1217utc_0010_raw.json'))['data']['data']['results']['platform_change_list']
BUD = [x for x in h if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP', 'UPDATE_CAMPAIGN_RUN_STATUS', 'UPDATE_AD_SET_RUN_STATUS')]
assert [(x['timestamp'], x['operation']) for x in BUD] == [('2026-12-17T10:49:26+0000', 'UPDATE_CAMPAIGN_RUN_STATUS'), ('2026-12-17T10:49:04+0000', 'UPDATE_AD_SET_RUN_STATUS'), ('2026-12-17T10:48:46+0000', 'CREATE_AD_SET'), ('2026-12-17T10:48:45+0000', 'CREATE_CAMPAIGN_GROUP'), ('2026-12-17T07:01:52+0000', 'UPDATE_CAMPAIGN_RUN_STATUS'), ('2026-12-17T07:01:48+0000', 'UPDATE_AD_SET_RUN_STATUS'), ('2026-12-17T07:01:30+0000', 'CREATE_AD_SET'), ('2026-12-17T07:01:29+0000', 'CREATE_CAMPAIGN_GROUP'), ('2026-12-17T01:33:56+0000', 'UPDATE_CAMPAIGN_RUN_STATUS'), ('2026-12-17T01:24:39+0000', 'UPDATE_CAMPAIGN_RUN_STATUS')], BUD   # 予算の変更なし・作成2本（ポータブルヒートシーラーv3・携帯電動シェーバーv3）と停止2本（健康サンダルv2・静電気ペット毛取りグローブ）だけ
bq = json.load(open(D + 'budgets_1218_raw.json'))['data']['data'].split('\n')[1:]
for l in bq:
    p = l.strip().split(',')
    if p[2] == 'ACTIVE': assert state[(REN.get(p[0], p[0]) if (REN.get(p[0], p[0]), p[1]) in state else p[0], p[1])] == int(p[3]), p
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・最後の変更', max(x['timestamp'] for x in BUD))
for k, v in state.items():
    if v: print('  ', k, v)
