# -*- coding: utf-8 -*-
"""12/23 16:40 ユーザー「きょうのcpmはさがってるってことよな？」: 0〜15時台どうしの CPM・CTR・1人呼ぶ値段と、今日の時間帯ごとの CVR（来訪あたり購入）。途中の数字"""
import json, csv, collections, re
out = []; P = lambda s: out.append(s)
M = {}
for l in json.load(open('meta_hour_1201_1223_raw.json'))['data']['data'].split('\n')[1:]:
    m = re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)', l)
    if m: M[(m[1], int(m[2]))] = [0 if x == 'null' else float(x) for x in m[3].split(',')]
def S(ds, hs):
    t = [0, 0, 0]
    for d in ds:
        for h in hs:
            for i, v in enumerate(M.get((d, h), (0, 0, 0))): t[i] += v
    return t
R = range(16)
f = lambda n, t: P(f'{n}: 広告費 {t[0]:,.0f}・表示 {t[1]:,.0f}・クリック {t[2]:,.0f}｜CPM {t[0]/t[1]*1000:,.0f}円｜1,000回で押す人 {t[2]/t[1]*1000:.1f}人｜1人呼ぶ値段 {t[0]/t[2]:.0f}円')
P('■ 0〜15時台どうし')
day = lambda a, b: [f'2026-12-{d:02d}' for d in range(a, b+1)]
f('12/01〜11 の平日', S([d for d in day(1, 11) if d[-2:] not in ('05', '06')], R)); f('12/15〜18', S(day(15, 18), R))
for d in range(19, 24): f(f'12/{d}', S(day(d, d), R))
r = {d: (lambda t: t[0]/t[1]*1000)(S([d], R)) for d in day(1, 23) if d != '2026-12-14'}
P('今日の順位（安いほうから・22日）: ' + str(sorted(r, key=r.get).index('2026-12-23')+1))
A = {}; norm = lambda s: s.replace(' ', '')
for l in json.load(open('meta_adset_1223_raw.json'))['data']['data'].split('\n')[1:]:
    p = l.strip().split(',')
    if len(p) >= 6: A[(norm(p[1]), norm(p[2]))] = [float(x) for x in p[-3:]]
B = collections.defaultdict(lambda: [0, 0, 0]); hd = None
for x in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8')):
    hd = hd or list(x)
    if x['date'] != '2026-12-22': continue
    k = (norm(x.get('campaign') or x.get('adcampaign_name')), norm(x.get('adset') or x.get('adset_name')))
    for i, c in enumerate(('cost', 'impressions', 'link_clicks')): B[k][i] += float(x.get(c) or x.get({'cost': 'spend', 'impressions': 'imp', 'link_clicks': 'clicks'}[c]) or 0)
both = [k for k in A if k in B and B[k][1] > 200 and A[k][1] > 200]
w = sum(A[k][1] for k in both)
c1 = sum(A[k][0] for k in both)/w*1000; c0 = sum(B[k][0]/B[k][1]*A[k][1] for k in both)/w*1000
P(f'\n■ 同じ広告セット {len(both)}本どうし（12/22 は終日・今日の表示の割合でそろえた・時間はそろっていない）: CPM {c0:,.0f} → {c1:,.0f}円（×{c1/c0:.2f}）')
D = json.load(open('shop_hour_1223_raw.json'))['data']; H = {int(x['hour_of_day']): [int(x[c]) for c in ('sessions', 'sessions_with_cart_additions', 'sessions_that_completed_checkout')] for x in D['h']['tableData']['rows']}
P('\n■ 今日の CVR（来訪あたり購入・ふだんの平日 約2.9%）')
for n, hs in (('0〜11時台', range(12)), ('12〜15時台', range(12, 16)), ('12時〜16:40', range(12, 17)), ('0時〜16:40', range(17))):
    t = [sum(H[h][i] for h in hs) for i in range(3)]; P(f'{n}: 来訪 {t[0]}・カート {t[1]}（{t[1]/t[0]:.1%}）・購入 {t[2]}（{t[2]/t[0]:.2%}）')
P('注文 ' + str(sum(int(x['orders']) for x in D['o']['tableData']['rows'])) + '件')
open('cpm_cvr_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out)); print(hd)
