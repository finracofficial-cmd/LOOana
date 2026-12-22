# -*- coding: utf-8 -*-
"""12/22 12時台: 今日（0〜11時台）の店と、6商品の「今日ここまで」が偶然の範囲か。7日の売上を 自分の広告の印つき／カタログ／印なし・ほか に分ける。"""
import json, csv, math, collections, statistics as st, io
R = '/home/user/LOOana/'
D = json.load(open('shop_h12_raw.json')); D = D.get('data', D)
T = lambda k: D[k]['tableData']['rows']
f = lambda x: float(x or 0)
out = []
def w(s=''): out.append(s); print(s)
def pois_le(k, m): return sum(math.exp(-m) * m ** i / math.factorial(i) for i in range(k + 1))
S = {r['day']: r for r in T('s1')}; O = {r['day']: r for r in T('o0')}
H = collections.defaultdict(lambda: [0, 0, 0])
for l in json.load(open('meta_hourly_raw.json'))['data']['data'].splitlines()[1:]:
    p = next(csv.reader(io.StringIO(l.strip()))); 
    if int(p[1][:2]) <= 11:
        for j in range(3): H[p[0]][j] += int(float(p[2 + j])) if p[2 + j] != 'null' else 0
days = [d for d in sorted(S) if d not in ('2026-12-14', '2026-12-22')]
def met(d):
    s = f(S[d]['sessions']); c = f(S[d]['sessions_with_cart_additions']); k = f(S[d]['sessions_that_reached_checkout']); q = f(S[d]['sessions_that_completed_checkout']); o = f(O[d]['orders']); n = f(O[d]['gross_sales']) + f(O[d]['discounts']); a = H[d]
    return dict(来訪=s, カート率=c / s * 100, 完了=q / k * 100 if k else 0, 注文=o, 注文率=o / s * 100, 売上広告費=n / a[0], 広告費=a[0], CPM=a[0] / a[1] * 1000, CTR=a[2] / a[1] * 100, CPC=a[0] / a[2])
w('# 12/22 0〜11時台（同じ時刻どうし・12/01〜12/21 の20日〔12/14 を除く〕）')
t = met('2026-12-22'); A = [met(d) for d in days]
for k in t:
    v = sorted(a[k] for a in A); w(f"  {k}: 今日 {t[k]:,.2f}｜20日 {v[0]:,.2f}〜{v[-1]:,.2f}・真ん中 {st.median(v):,.2f}｜今日より低い日 {sum(x < t[k] for x in v)}/20")
r_ = sum(f(O[d]['orders']) for d in days) / sum(f(S[d]['sessions']) for d in days)
w(f"  注文の見込み（過去の同じ時刻の割合 {r_*100:.2f}%）{t['来訪']*r_:.1f}件 → 実際 {t['注文']:.0f}（この数以下 {pois_le(int(t['注文']), t['来訪']*r_)*100:.0f}%）・来訪×3% ＝ {t['来訪']*.03:.1f}")
# 6商品: 今日ここまで（印つき・来訪からの見込み）
w(''); w('# 6商品の今日ここまで（印つきの来訪から。カート・注文の見込みは 12/15〜21 の同じ広告の割合）')
U = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
for r in T('u1'):
    x = U[r['utm_content']][r['day']]
    for j, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): x[j] += int(f(r[k]))
ADS = {'快適マジックインソール v4-2': ['52592594340212', '52593663466412'], '高見えレザードアポケット v2': ['52592748447212', '52593667485212'], 'クリアビューレインガードフィルム v2 コピー': ['52593672799012'],
       'ワイド水切りワイパー': ['52583270619612', '52585526941412'], '伸縮ガラスクリーナー（主・sabu）': ['52565416390412', '52590122221812', '52574893796212'], '電動スピンスクラバー': ['52593798792412']}
D7 = [f'2026-12-{d}' for d in range(15, 22)]
for n, ids in ADS.items():
    b = [sum(U[i][d][j] for i in ids for d in D7) for j in range(4)]; a = [sum(U[i]['2026-12-22'][j] for i in ids) for j in range(4)]
    mc, mo = a[0] * b[1] / b[0], a[0] * b[3] / b[0]
    w(f"  {n}: 7日 来訪 {b[0]}・カート {b[1]}（{b[1]/b[0]*100:.1f}%）・完了 {b[3]}（{b[3]/b[0]*100:.1f}%）｜今日 来訪 {a[0]}・カート {a[1]}（見込み {mc:.1f}・この数以下 {pois_le(a[1], mc)*100:.0f}%）・完了 {a[3]}（見込み {mo:.1f}・この数以下 {pois_le(a[3], mo)*100:.0f}%）")
open('today_six_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
