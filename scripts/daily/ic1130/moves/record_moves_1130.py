# -*- coding: utf-8 -*-
"""11/30 04:3x「広告費変えたよ」: Meta の変更履歴（UTC 11/29＝日本時間 11/29 09:00〜）から、11/30 のスナップショット（03:05 の確認）より後の操作を読み、
data/budget-snapshots.csv に 2026-11-30a として足す。朝の一覧の5件のうち、動いていない3件は直読（広告セットの日予算）で今の額を確かめる。
入力: meta_history_1129utc_0438_raw.json・direct_{film,insole,4in1,visor,clip}_0439_raw.json・data/budget-snapshots.csv"""
import json, os, csv, datetime
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
H = json.load(open(D0 + 'meta_history_1129utc_0438_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: (datetime.datetime.strptime(t[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9))
SN = {}; rows = list(csv.reader(open('data/budget-snapshots.csv', newline='')))
for r in rows[1:]:
    if r and r[0] == '2026-11-30': SN[r[2]] = (r[1], int(r[3]))
assert len(SN) == 27 and sum(v for _, v in SN.values()) == 196500 and not any(r and r[0] == '2026-11-30a' for r in rows)
out = []; add = []
def P(s): print(s); out.append(s)
user = [h for h in H if h['actor_name'] != 'Meta' and jst(h['timestamp']) > datetime.datetime(2026, 11, 30, 3, 5)]
P(f"変更履歴（取得 11/30 04:38・いちばん新しい操作 {jst(H[0]['timestamp']):%m/%d %H:%M:%S}）: 11/30 03:05 より後のユーザーの操作 {len(user)}件（どれも Ads Manager App for iOS）")
for h in sorted(user, key=lambda x: x['timestamp']):
    cv = h['change_values']; assert 'iOS' in h['application_name']
    if h['operation'] == 'UPDATE_AD_SET_BUDGET':
        o = cv['old_value']['old_value']; n = cv['new_value']['new_value']; camp, was = SN[h['campaign_name']]; assert was == o, (h['campaign_name'], was, o)
        P(f"  {jst(h['timestamp']):%H:%M:%S} {h['campaign_name']}: 日予算 {o:,} → {n:,}（{n-o:+,}・{n/o-1:+.1%}）"); add.append(['2026-11-30a', camp, h['campaign_name'], str(n)])
    elif '処理待ち' in (cv.get('old_value'), cv.get('new_value')): pass   # 予算を変えたときに一緒に出る「処理待ち」の出入り
    else: raise SystemExit(('知らない操作', h['operation'], h['campaign_name']))
assert [(a[2], a[3]) for a in add] == [('2WAY防眩サンバイザー', '16000'), ('360°マルチクリップ車載スマホホルダー', '8000')], add
# 直読（04:39）: 動いた2本は新しい額・朝の一覧にあって動いていない3本は前の額のまま
DR = {}
for k in ('film', 'insole', '4in1', 'visor', 'clip'):
    c = json.load(open(D0 + f'direct_{k}_0439_raw.json'))['data']['data']['results'][0]; ag = c['ad_groups'][0]; DR[ag['name']] = ag['daily_budget']
assert DR == {'クリアビューレインガードフィルムv2': 16000, '快適マジックインソール v3': 12000, '4-in-1マルチクリーナー': 11000, '2WAY防眩サンバイザー': 16000, '360°マルチクリップ車載スマホホルダー': 8000}, DR
P('直読（04:39・広告セットの日予算）: ' + '・'.join(f'{k} {v:,}' for k, v in DR.items()))
LIST = {'クリアビューレインガードフィルムv2': 20000, '2WAY防眩サンバイザー': 16000, '快適マジックインソール v3': 14400, '4-in-1マルチクリーナー': 13200, '360°マルチクリップ車載スマホホルダー': 8000}
P('朝の一覧（5件）との照らし合わせ: ' + '・'.join(f"{k} {'済み' if DR[k] == v else f'まだ（今 {DR[k]:,}・一覧 {v:,}）'}" for k, v in LIST.items()))
tot = sum(v for _, v in SN.values()); new = tot + sum(int(a[3]) - SN[a[2]][1] for a in add)
P(f"日予算の合計 {tot:,} → {new:,}（一覧どおり全部なら 207,100）・配信中 13本のまま")
with open('data/budget-snapshots.csv', 'a', newline='') as f: csv.writer(f, lineterminator='\r\n').writerows(add)
open(D0 + 'record_moves_1130.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
