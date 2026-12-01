# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-12-02 の全体スナップショットを足す（12/02 01:2x）。
もと＝2026-12-01 の全体＋途中の記録 a（00:14〜00:15 ワイパー 24,000→20,000・フィルム v2 16,000→12,000・サンバイザー 16,000→20,000・ドアクッション停止）・b（16:52 ビジュアル耳かきv2 8,000 出稿）。
確かめ方: ①data_query（budgets_1202.txt・01:2x）: 配信中の広告セットと日予算が記録と同じ（今回は1日古い値は出ていない）
②配信中のキャンペーンの一覧（campaigns_enabled_1202_raw.json）と同じであること
③変更履歴（UTC 11/30〜12/01・12/02 01:25 取得）: 12/01 00:15 の記録（a）と 16:52 の出稿（b）のほかに、ユーザーの予算の変更・停止・出稿が無いこと"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-12-02'
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict()
for r in rows:
    if r['snapshot_date'] == '2026-12-01': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert len(state) == 28 and sum(state.values()) == 206500, (len(state), sum(state.values()))
for lab, cnt in (('2026-12-01a', 4), ('2026-12-01b', 1)):
    n = 0
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget']); n += 1
    assert n == cnt, lab
assert len(state) == 29 and sum(state.values()) == 202500, (len(state), sum(state.values()))
H = lambda f: json.load(open(f))['data']['data']['results']['platform_change_list']
# ② 配信中の一覧
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1202_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
# ① data_query
seen = set()
for l in open(D + 'budgets_1202.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a); assert k in state, ('記録にない広告セット', k)
    if st == 'CAMPAIGN_PAUSED': assert state[k] == 0, ('止めたキャンペーンの記録が 0 でない', k); continue
    seen.add(k); assert st == 'ACTIVE' and state[k] == int(b), ('data_query と記録が違う', k, state[k], st, b)
assert {k for k, v in state.items() if v > 0} == seen, '予算のある広告セットと data_query の広告セットが違う'
# ③ 変更履歴
h = H(D + 'meta_history_1130_1201utc_0125_raw.json')
assert all(x['timestamp'][:10] in ('2026-11-30', '2026-12-01') for x in h)
proc = lambda x: '処理待ち' in (x['change_values'].get('old_value'), x['change_values'].get('new_value'))
t0 = '2026-11-30T15:00'   # 12/01 00:00（前のスナップショット 2026-12-01 のあと）
later = [x for x in sorted(h, key=lambda x: x['timestamp']) if x['timestamp'] > t0]
chg = [x for x in later if x['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_AD', 'CREATE_CAMPAIGN_GROUP') or (x['operation'].endswith('RUN_STATUS') and x['actor_name'] != 'Meta' and not proc(x))]
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
desc = [f"{jst(x['timestamp'])} {x['operation']} {x['campaign_name']}" for x in chg]
known = {('UPDATE_AD_SET_BUDGET', 'ワイド水切りワイパー'), ('UPDATE_AD_SET_BUDGET', 'クリアビューレインガードフィルムv2'), ('UPDATE_AD_SET_BUDGET', '2WAY防眩サンバイザー'),
         ('UPDATE_CAMPAIGN_RUN_STATUS', 'マグネットドアクッション'), ('CREATE_CAMPAIGN_GROUP', 'ビジュアル耳かきv2'), ('CREATE_AD_SET', 'ビジュアル耳かきv2'), ('CREATE_AD', 'A')}
assert {(x['operation'], x['campaign_name']) for x in chg} == known and len(chg) == 7, desc
other = [f"{jst(x['timestamp'])} {x['operation']}（{x['actor_name'] if x['actor_name'] == 'Meta' else 'ユーザー'}）" for x in later if x not in chg and not (x['operation'].endswith('RUN_STATUS') and proc(x))]
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\r\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・12/01 00:00 のあとの予算の変更／停止／出稿', desc, '・そのほかの記録', other, '・いちばん新しい記録', max(x['timestamp'] for x in h))
