# -*- coding: utf-8 -*-
"""budget-snapshots.csv に 2026-11-29 の全体スナップショットを足す（11/29 08:1x）。
もと＝2026-11-28 の全体＋途中の記録 a（06:44 ガラスクリーナー主力 21,000→18,000・ノーズ v2 10,000→12,000）。
確かめ方: ①data_query（budgets_1129.txt・08:1x。今の値が出ている）: 配信中の広告セットは記録と同じ
②配信中のキャンペーンの一覧（campaigns_enabled_1129_raw.json）と同じであること
③変更履歴: 11/28 04:35（o1127/meta_history_1127utc_0435_raw.json）のあと 11/29 08:15 まで、記録していない予算の変更・停止・出稿が無いこと。
  読んだのは UTC 11/27 の全部（11/28 06:53 取得）・UTC 11/27 の新しい8件（11/29 08:16 取得。いちばん新しいのは 06:44:53＝その日の残りに操作なし）・UTC 11/28 の全部（11/29 08:15 取得）"""
import csv, os, json, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../data/budget-snapshots.csv'; LAB = '2026-11-29'
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '携帯電動シェーバーv2': '携帯電動シェーバー', '快適マジックインソール v3': '快適マジックインソール'}
rows = list(csv.DictReader(open(F))); assert not any(r['snapshot_date'] == LAB for r in rows), '追記済み'
state = collections.OrderedDict()
for r in rows:
    if r['snapshot_date'] == '2026-11-28': state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
assert len(state) == 26 and sum(state.values()) == 185500, (len(state), sum(state.values()))
for lab in ('2026-11-28a',):
    n = 0
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget']); n += 1
    assert n == 2, lab
H = lambda f: json.load(open(f))['data']['data']['results']['platform_change_list']
# ② 配信中の一覧
enabled = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_1129_raw.json'))['data']['data']['results']}
assert {k[0] for k, v in state.items() if v > 0} == enabled, (enabled ^ {k[0] for k, v in state.items() if v > 0})
# ① data_query
seen = set()
for l in open(D + 'budgets_1129.txt'):
    if l[0] == '#': continue
    c, a, st, b, cost = l.strip().split(','); k = (REN.get(c, c), a); seen.add(k); assert k in state, ('記録にない広告セット', k)
    assert st == 'ACTIVE' and state[k] == int(b), ('data_query と記録が違う', k, state[k], st, b)
assert {k for k, v in state.items() if v > 0} == seen, '予算のある広告セットと data_query の広告セットが違う'
# ③ 変更履歴
chain = ['../o1127/meta_history_1127utc_0435_raw.json', '../ic1128/moves/meta_history_1127utc_0653_raw.json', 'meta_history_1127utc_0816_top8_raw.json', 'meta_history_1128utc_0815_raw.json']
hs = [H(D + f) for f in chain]
assert min(h['timestamp'] for h in hs[1]) < max(h['timestamp'] for h in hs[0])            # UTC 11/27 の全部（06:53 取得）は 04:35 の取得とつながっている
assert max(h['timestamp'] for h in hs[2]) == max(h['timestamp'] for h in hs[1])            # 11/29 に取り直した UTC 11/27 のいちばん新しい操作は、06:53 に見たものと同じ（＝その後 UTC 11/27 のうちに操作なし）
assert all(h['timestamp'].startswith('2026-11-28') for h in hs[3])                         # UTC 11/28 は1日ぶん全部（1件）
allh = {(h['timestamp'], h['operation'], h['campaign_id']): h for x in hs for h in x}
t0 = '2026-11-27T19:35'   # 11/28 04:35（前のスナップショットの確認の時刻）
later = [h for k, h in sorted(allh.items()) if h['timestamp'] > t0]
proc = lambda h: '処理待ち' in (h['change_values'].get('old_value'), h['change_values'].get('new_value'))   # 予算を変えたときに一緒に出る「処理待ち」の出入り
chg = [h for h in later if h['operation'] in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_BUDGET', 'CREATE_AD_SET', 'CREATE_AD', 'CREATE_CAMPAIGN_GROUP') or (h['operation'].endswith('RUN_STATUS') and h['actor_name'] != 'Meta' and not proc(h))]
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
desc = [f"{jst(h['timestamp'])} {h['operation']} {h['campaign_name']}" for h in chg]
known = {('UPDATE_AD_SET_BUDGET', '伸縮ガラスクリーナー'), ('UPDATE_AD_SET_BUDGET', 'スマートノーズEMS美顔器v2')}
assert {(h['operation'], h['campaign_name']) for h in chg} == known and len(chg) == 2, desc
other = [f"{jst(h['timestamp'])} {h['operation']}（{h['actor_name'] if h['actor_name'] == 'Meta' else 'ユーザー'}）" for h in later if h not in chg and not (h['operation'].endswith('RUN_STATUS') and proc(h))]
with open(F, 'a', newline='') as f:
    w = csv.writer(f, lineterminator='\r\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in state.items()]
print(LAB, len(state), '行・合計', sum(state.values()), '・配信中', len(enabled), 'キャンペーン・11/28 04:35 のあとの予算の変更／停止／出稿', desc, '・そのほかの記録', other, '・いちばん新しい操作', max(h['timestamp'] for h in hs[3]))
