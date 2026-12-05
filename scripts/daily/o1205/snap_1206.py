# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-06 の全体スナップショットを足す（12/06 00:2x）。
もと＝2026-12-05 の全体＋途中の記録 a（02:19〜02:42 スマートノーズEMS美顔器v2 16,000・ナノガラス爪やすり 11,000・ワイド水切りワイパー 13,000）・b（10:47 ドアサイド収納ボックス 停止）。
確かめ方: ①data_query（budgets_1206.txt・00:0x）: 配信中の広告セットと日予算が記録と同じ（今回は1日古い値の行は無い）
②配信中のキャンペーンの一覧（campaigns_enabled_1206_raw.json）と同じであること
③変更履歴（ic1205/moves・ic1205/h10・o1205）: 12/05 00:00 のあとの予算の変更・停止・出稿が a・b と同じ。
　ほかは広告セットの状態の移り変わり・課金（11:08・22:20）だけ"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-06'
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict()
for r in rows:
    if r['snapshot_date'] == '2026-12-05': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert len(state) == 31 and sum(state.values()) == 189500, (len(state), sum(state.values()))
before = dict(state)
for lab, cnt in (('2026-12-05a', 3), ('2026-12-05b', 1)):
    n = 0
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget']); n += 1
    assert n == cnt, lab
assert len(state) == 31 and sum(state.values()) == 183500, (len(state), sum(state.values()))
STALE = set()   # 今回は data_query の日予算が全部いまの値
# ② 配信中の一覧
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1206_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
# ① data_query
seen = set()
for l in open(D + 'budgets_1206.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a); assert k in state, ('記録にない広告セット', k)
    if st == 'CAMPAIGN_PAUSED': assert state[k] == 0, ('止めたキャンペーンの記録が 0 でない', k); continue
    seen.add(k); assert st == 'ACTIVE', k
    if k in STALE: assert before[k] == int(b) and state[k] != int(b), ('1日古い値のはずの行', k, before[k], state[k], b)
    else: assert state[k] == int(b), ('data_query と記録が違う', k, state[k], b)
assert {k for k, v in state.items() if v > 0} == seen, '予算のある広告セットと data_query の広告セットが違う'
# ③ 変更履歴
H = lambda f: json.load(open(f))['data']['data']['results']['platform_change_list']
h = H(D + '../ic1205/moves/meta_history_1204utc_0244_raw.json') + H(D + '../ic1205/h10/meta_history_1204utc_1112_raw.json') + H(D + '../ic1205/h10/meta_history_1205utc_1153_raw.json') + H(D + 'meta_history_1205utc_0005_raw.json')
h = list({(x['timestamp'], x['operation'], x['campaign_id']): x for x in h}.values())
t0 = '2026-12-04T15:00'   # 12/05 00:00
later = sorted([x for x in h if x['timestamp'] > t0], key=lambda x: x['timestamp'])
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
BUD = [x for x in later if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP') or (x['operation'] in ('UPDATE_CAMPAIGN_RUN_STATUS',))]
got = sorted((x['operation'], x['campaign_name']) for x in BUD)
assert got == sorted([('UPDATE_AD_SET_BUDGET', 'スマートノーズEMS美顔器v2'), ('UPDATE_AD_SET_BUDGET', 'ナノガラス爪やすり'), ('UPDATE_AD_SET_BUDGET', 'ワイド水切りワイパー'), ('UPDATE_CAMPAIGN_RUN_STATUS', 'ドアサイド収納ボックス')]), got
other = [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}（{'Meta' if x['actor_name'] == 'Meta' else 'ユーザー'}）" for x in later if x not in BUD and not x['operation'].endswith('RUN_STATUS')]
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\r\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・12/05 00:00 のあとの予算の変更・出稿', [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}" for x in BUD], '・そのほかの記録', other, '・いちばん新しい記録', max(x['timestamp'] for x in h))
