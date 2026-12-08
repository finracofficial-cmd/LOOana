# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-09 の全体スナップショットを足す（12/09 00:0x）。
もと＝2026-12-08 の全体＋途中の記録 a（00時台 伸縮ガラスクリーナー 主・sabu 14,000／ナノガラス脱毛パッド２ 25,000／快適マジックインソール v3 8,000／ワイド水切りワイパー 10,000／ナノガラス爪やすり 8,000／00:19 右打ち用グリップトレーナー 停止）・
b（15:09 姿勢サポートチェア 再開 8,000）・c（18:58 ディスペンサーv3 8,000 出稿）・d（19:59 伸縮ガラスクリーナー 主・sabu 14,000→11,000）。
確かめ方: ①data_query（budgets_1209.txt・00:0x）: 配信中の広告セットと日予算が記録と同じ（今回は1日古い値は出ていない）。右打ち用グリップトレーナーは CAMPAIGN_PAUSED
②配信中のキャンペーンの一覧（campaigns_enabled_1209_raw.json）と同じであること
③変更履歴（meta_history_1208utc_0005_raw.json＝UTC 12/08 の全部＝12/08 09:00〜12/09 09:00 JST）: 12/08 09:00 のあとの予算の変更・再開・出稿が b〜d と同じ（a は 00時台＝UTC 12/07 で、ic1208/moves の記録で確かめ済み）"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-09'
REN = {'伸縮ワックス洗車ブラシv2': '伸縮ワックス洗車ブラシ', 'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール', 'ディスペンサーv3': '壁掛けディスペンサー'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict()
for r in rows:
    if r['snapshot_date'] == '2026-12-08': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert len(state) == 35 and sum(state.values()) == 183000, (len(state), sum(state.values()))
for lab, cnt in (('2026-12-08a', 7), ('2026-12-08b', 1), ('2026-12-08c', 1), ('2026-12-08d', 2)):
    n = 0
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget']); n += 1
    assert n == cnt, (lab, n)
assert len(state) == 37 and sum(state.values()) == 185000, (len(state), sum(state.values()))
# ② 配信中の一覧
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1209_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
# ① data_query
seen = set()
for l in open(D + 'budgets_1209.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a); assert k in state, ('記録にない広告セット', k)
    if st == 'CAMPAIGN_PAUSED': assert state[k] == 0, ('止めたキャンペーンの記録が 0 でない', k); continue
    seen.add(k); assert st == 'ACTIVE', k; assert state[k] == int(b), ('data_query と記録が違う', k, state[k], b)
assert {k for k, v in state.items() if v > 0} == seen, '予算のある広告セットと data_query の広告セットが違う'
# ③ 変更履歴（UTC 12/08）
h = json.load(open(D + 'meta_history_1208utc_0005_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
BUD = [x for x in h if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP', 'UPDATE_CAMPAIGN_RUN_STATUS')]
got = sorted((x['operation'], x['campaign_name']) for x in BUD)
assert got == sorted([('UPDATE_CAMPAIGN_RUN_STATUS', '姿勢サポートチェア'), ('UPDATE_AD_SET_BUDGET', '姿勢サポートチェア'), ('CREATE_CAMPAIGN_GROUP', 'ディスペンサーv3'), ('CREATE_AD_SET', 'ディスペンサーv3'), ('UPDATE_CAMPAIGN_RUN_STATUS', 'ディスペンサーv3'),
                      ('UPDATE_AD_SET_BUDGET', '伸縮ガラスクリーナー'), ('UPDATE_AD_SET_BUDGET', '伸縮ガラスクリーナー sabu')]), got
nv = sorted((x['campaign_name'], x['change_values']['new_value']['new_value']) for x in BUD if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'CREATE_AD_SET'))
assert nv == sorted([('姿勢サポートチェア', 8000), ('ディスペンサーv3', 8000), ('伸縮ガラスクリーナー', 11000), ('伸縮ガラスクリーナー sabu', 11000)]), nv
other = [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}（{'Meta' if x['actor_name'] == 'Meta' else 'ユーザー'}）" for x in h if x not in BUD and not x['operation'].endswith('RUN_STATUS')]
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・12/08 09:00 のあとの予算の変更・出稿', [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}" for x in BUD], '・そのほかの記録', other)
