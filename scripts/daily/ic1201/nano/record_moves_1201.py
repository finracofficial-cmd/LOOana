# -*- coding: utf-8 -*-
"""12/01 00:3x「広告費調整したよ」: Meta の変更履歴（UTC 11/30〜12/01）から、12/01 のスナップショット（00時台）より後の操作を読み、
data/budget-snapshots.csv に 2026-12-01a として足す。止めたキャンペーンは 0 として記録する（これまでどおり）。
入力: meta_history_1130utc_0033_raw.json・campaigns_enabled_0034_raw.json・direct_{wiper,film,visor}_0035_raw.json"""
import json, os, csv, datetime
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
H = json.load(open(D0 + 'meta_history_1130utc_0033_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: (datetime.datetime.strptime(t[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9))
SN = {}; rows = list(csv.reader(open('data/budget-snapshots.csv', newline='')))
for r in rows[1:]:
    if r and r[0] == '2026-12-01': SN[r[2]] = (r[1], int(r[3]))
assert len(SN) == 28 and sum(v for _, v in SN.values()) == 206500 and not any(r and r[0] == '2026-12-01a' for r in rows)
out = []; add = []
def P(s): print(s); out.append(s)
user = [h for h in H if h['actor_name'] != 'Meta' and jst(h['timestamp']) > datetime.datetime(2026, 12, 1, 0, 0)]
P(f"変更履歴（取得 12/01 00:33・いちばん新しい操作 {jst(H[0]['timestamp']):%m/%d %H:%M:%S}）: 12/01 0時より後のユーザーの操作 {len(user)}件（どれも Ads Manager App for iOS）")
for h in sorted(user, key=lambda x: x['timestamp']):
    cv = h['change_values']; assert 'iOS' in h['application_name']
    if h['operation'] == 'UPDATE_AD_SET_BUDGET':
        o = cv['old_value']['old_value']; n = cv['new_value']['new_value']; camp, was = SN[h['campaign_name']]; assert was == o, (h['campaign_name'], was, o)
        P(f"  {jst(h['timestamp']):%H:%M:%S} {h['campaign_name']}: 日予算 {o:,} → {n:,}（{n-o:+,}・{n/o-1:+.1%}）"); add.append(['2026-12-01a', camp, h['campaign_name'], str(n)])
    elif h['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS' and cv['new_value'] == 'オフ':
        camp, was = SN[h['campaign_name']]
        P(f"  {jst(h['timestamp']):%H:%M:%S} {h['campaign_name']}: キャンペーンを停止（アクティブ → オフ・日予算 {was:,}）"); add.append(['2026-12-01a', camp, h['campaign_name'], '0'])
    elif '処理待ち' in (cv.get('old_value'), cv.get('new_value')): pass   # 予算を変えたときに一緒に出る「処理待ち」の出入り
    else: raise SystemExit(('知らない操作', h['operation'], h['campaign_name']))
assert [(a[2], a[3]) for a in add] == [('ワイド水切りワイパー', '20000'), ('クリアビューレインガードフィルムv2', '12000'), ('2WAY防眩サンバイザー', '20000'), ('マグネットドアクッション', '0')], add
DR = {}
for k in ('wiper', 'film', 'visor'):
    c = json.load(open(D0 + f'direct_{k}_0035_raw.json'))['data']['data']['results'][0]; ag = c['ad_groups'][0]; DR[ag['name']] = (ag['daily_budget'], ag['status'])
assert DR == {'ワイド水切りワイパー': (20000, 'ENABLED'), 'クリアビューレインガードフィルムv2': (12000, 'ENABLED'), '2WAY防眩サンバイザー': (20000, 'ENABLED')}, DR
EN = [c['name'] for c in json.load(open(D0 + 'campaigns_enabled_0034_raw.json'))['data']['data']['results']]
assert 'マグネットドアクッション' not in EN and len(EN) == 13, EN
P('直読（00:34〜00:35）: ' + '・'.join(f'{k} {v[0]:,}' for k, v in DR.items()) + f"・配信中のキャンペーン {len(EN)}本（ドアクッションは入っていない）")
LIST = {'ワイド水切りワイパー': 20000, 'クリアビューレインガードフィルムv2': 12000, '2WAY防眩サンバイザー': 20000, 'マグネットドアクッション': 6400}
P('朝の一覧（4件）との照らし合わせ: ワイパー 済み・レインガードフィルム v2 済み・サンバイザー 済み・ドアクッションは一覧の 8,000→6,400 ではなく停止（一覧にない変更）')
tot = sum(v for _, v in SN.values()); new = tot + sum(int(a[3]) - SN[a[2]][1] for a in add)
assert new == 194500
P(f"日予算の合計 {tot:,} → {new:,}（一覧どおりなら 200,900）・配信中 14本 → 13本")
with open('data/budget-snapshots.csv', 'a', newline='') as f: csv.writer(f, lineterminator='\r\n').writerows(add)
open(D0 + 'record_moves_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
