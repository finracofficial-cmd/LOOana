# -*- coding: utf-8 -*-
"""12/05 02時台 ユーザー「一旦広告費は調整したわ」→ 変更履歴と直読で中身を確かめて記録する。
変更履歴（UTC 12/04・12/05 02:44 取得）に予算の行があるのは3件。履歴に出ない変更がありうる（12/04 の例）ので、残りの11キャンペーンは直読（ad_group の daily_budget）で 12/05 の全体の記録と同じことを確かめる。
data_query の日予算（02:45 取得）は3件とも変更前の値＝今回も古い（正にしない）"""
import json, csv, os, glob
D = os.path.dirname(os.path.abspath(__file__)) + '/'; F = D + '../../../../data/budget-snapshots.csv'
h = json.load(open(D + 'meta_history_1204utc_0244_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
bud = sorted([(x['timestamp'], x['campaign_name'], x['change_values']['old_value']['old_value'], x['change_values']['new_value']['new_value']) for x in h if x['operation'] == 'UPDATE_AD_SET_BUDGET' and x['timestamp'] > '2026-12-04T15:00'])
assert [(b[1], b[2], b[3]) for b in bud] == [('スマートノーズEMS美顔器v2', 14000, 16000), ('ナノガラス爪やすり', 8000, 11000), ('ワイド水切りワイパー', 16000, 13000)], bud
other = [x for x in h if x['timestamp'] > '2026-12-04T15:00' and x['operation'] not in ('UPDATE_AD_SET_BUDGET', 'UPDATE_AD_SET_RUN_STATUS')]; assert not other, other   # 12/05 00:00 以降は予算の3件と、それに伴う広告セットの状態の移り変わりだけ
rows = list(csv.DictReader(open(F))); state = {(r['campaign'], r['adset']): int(r['daily_budget']) for r in rows if r['snapshot_date'] == '2026-12-05'}
assert len(state) == 31 and sum(state.values()) == 189500
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '快適マジックインソール v3': '快適マジックインソール'}
seen = {}
for f in sorted(glob.glob(D + 'direct_*_raw.json')):
    c = json.load(open(f))['data']['data']['results'][0]
    for g in c['ad_groups']:
        if g['status'] != 'ENABLED': continue
        k = (REN.get(c['name'], c['name']), g['name']); seen[k] = g['daily_budget']; assert state[k] == g['daily_budget'], ('直読と記録が違う', k, state[k], g['daily_budget'])
en = {REN.get(c['name'], c['name']) for c in json.load(open(D + 'campaigns_enabled_0250_raw.json'))['data']['data']['results']}
CH = {('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'): 16000, ('ナノガラス爪やすり', 'ナノガラス爪やすり'): 11000, ('ワイド水切りワイパー', 'ワイド水切りワイパー'): 13000}
assert {k for k, v in state.items() if v > 0} == set(seen) | set(CH) and en == {k[0] for k, v in state.items() if v > 0}   # 配信中の広告セットは、直読した13 ＋ 履歴に予算の行がある3 で全部
new = {**state, **CH}; LAB = '2026-12-05a'
if not any(r['snapshot_date'] == LAB for r in rows):
    with open(F, 'a', newline='') as f:
        w = csv.writer(f, lineterminator='\r\n'); [w.writerow([LAB, k[0], k[1], v]) for k, v in CH.items()]
out = ['■ 12/05 の予算の変更（変更履歴 UTC 12/04・02:44 取得／操作は iPhone の広告マネージャ）']
for t, n, a, b in bud: out.append(f"  {jst(t)} {n}: {a:,} → {b:,}（{b/a-1:+.1%}）")
out.append(f"  直読（02:47〜02:50）で変わっていないことを確かめた広告セット {len(seen)}: " + '・'.join(f"{k[1]} {v:,}" for k, v in seen.items()))
out.append(f"  日予算の合計 {sum(state.values()):,} → {sum(new.values()):,}・配信中 {len(en)}キャンペーン")
dq = json.load(open(D + 'budgets_dataquery_0245_raw.json'))['data']['data']
out.append('  data_query の日予算（02:45）は スマートノーズEMS美顔器v2 14000・ワイド水切りワイパー 16000・ナノガラス爪やすり 8000＝3件とも変更前の値: ' + str(all(s in dq for s in ('スマートノーズEMS美顔器v2,ACTIVE,14000', 'ワイド水切りワイパー,ACTIVE,16000', 'ナノガラス爪やすり,ACTIVE,8000'))))
open(D + 'record_moves_1205.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
