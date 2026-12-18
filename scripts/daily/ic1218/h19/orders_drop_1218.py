# -*- coding: utf-8 -*-
"""12/18 19時台 ユーザー「ふつうのしょうひんのちゅうもんもへりすぎ」: 注文が減った理由を、週ごと（来訪・広告費・買う割合）と、今日の商品ごと（同じ時刻で切った比べ）で分ける。
入力: shop_h19_1218_raw.json（Shopify・19:45 取得）/ data/daily/daily_ad.csv（Meta 広告費・12/17 まで）/ meta_today_1945_raw.json"""
import json, csv, math, collections, re, datetime
R = json.load(open('shop_h19_1218_raw.json', encoding='utf-8'))['data']
def rows(k): return R[k]['tableData']['rows']
S = {r['day']: r for r in rows('dsales')}; V = {r['day']: r for r in rows('dsess')}
AD = collections.defaultdict(float)
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad.csv', encoding='utf-8')):
    AD[r['date']] += float(r['cost'])
out = []
def P(s=''): out.append(s)
def pois_le(k, lam): return sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k + 1))
d0 = datetime.date(2026, 11, 20)
P('■ 週ごと（7日ずつ・終日・12/17 まで）')
P('期間 | 注文/日 | 来訪/日 | 来た100人の注文 | 広告費/日 | 広告費1,000円あたりの来訪 | 売上(値引後)/日')
W = []
for w in range(4):
    days = [(d0 + datetime.timedelta(days=w * 7 + i)).isoformat() for i in range(7)]
    o = sum(int(S[d]['orders']) for d in days); v = sum(int(V[d]['sessions']) for d in days)
    sale = sum(int(S[d]['gross_sales']) + int(S[d]['discounts']) for d in days); ad = sum(AD[d] for d in days)
    W.append((days[0], days[-1], o, v, ad, sale))
    P(f"{days[0][5:]}〜{days[-1][5:]} | {o/7:.1f} | {v/7:,.0f} | {o/v*100:.2f} | {ad/7:,.0f} | {v/ad*1000:.1f} | {sale/7:,.0f}")
a, b = W[0], W[3]
P(f"最初の週 → 最後の週: 注文 ×{b[2]/a[2]:.2f} ＝ 来訪 ×{b[3]/a[3]:.2f} × 来た人の買う割合 ×{(b[2]/b[3])/(a[2]/a[3]):.2f}")
P(f"  来訪 ×{b[3]/a[3]:.2f} ＝ 広告費 ×{b[4]/a[4]:.2f} × 広告費あたりの来訪 ×{(b[3]/b[4])/(a[3]/a[4]):.2f}")
P()
# 同じ時刻（0〜18時台）で切った比べ
C = {r['day']: r for r in rows('csales')}; CV = {r['day']: r for r in rows('csess')}
past = [d for d in sorted(C) if d < '2026-12-18'][-21:]
to, tv = int(C['2026-12-18']['orders']), int(CV['2026-12-18']['sessions'])
po = [int(C[d]['orders']) for d in past]; pv = [int(CV[d]['sessions']) for d in past]
rate = sum(po) / sum(pv)
lam = tv * rate
P('■ 今日 0〜18時台（同じ時刻で切った過去21日 11/27〜12/17 と比べ）')
P(f"注文 {to}（過去21日 {min(po)}〜{max(po)}・真ん中 {sorted(po)[10]}・今日より少ない日 {sum(x < to for x in po)}/21）")
P(f"来訪 {tv:,}（{min(pv):,}〜{max(pv):,}・真ん中 {sorted(pv)[10]:,}・今日より少ない日 {sum(x < tv for x in pv)}/21）")
P(f"来訪あたりの注文 {to/tv*100:.2f}%（21日の合計 {rate*100:.2f}%）→ 来訪からの見込み {lam:.1f}件・この数以下 {pois_le(to, lam)*100:.0f}%")
tc = int(CV['2026-12-18']['sessions_with_cart_additions']); pc = sum(int(CV[d]['sessions_with_cart_additions']) for d in past)
P(f"カートに入れる割合 {tc/tv*100:.2f}%（21日 {pc/sum(pv)*100:.2f}%・見込み {tv*pc/sum(pv):.1f} → {tc}・この数以下 {pois_le(tc, tv*pc/sum(pv))*100:.1f}%）")
P()
# 商品ごと（0〜18時台・12/04〜12/17 の14日と比べ）
def short(t):
    if t is None: return None
    t = re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
    return t
PR = collections.defaultdict(dict)
for r in rows('cprod'):
    n = short(r['product_title'])
    if not n or 'VIP' in n or n == '優先配送': continue
    PR[n][r['day']] = PR[n].get(r['day'], 0) + int(r['orders'])
days14 = [(datetime.date(2026, 12, 4) + datetime.timedelta(days=i)).isoformat() for i in range(14)]
P('■ 商品ごと（0〜18時台の注文・今日 ↔ 12/04〜12/17 の14日の平均）')
P('商品 | 今日 | 14日の平均 | この数以下の確率 | 直近7日（12/11〜17）の平均')
lst = []
for n, dd in PR.items():
    m14 = sum(dd.get(d, 0) for d in days14) / 14; m7 = sum(dd.get(d, 0) for d in days14[7:]) / 7
    t = dd.get('2026-12-18', 0)
    if m14 < 1 and t == 0: continue
    lst.append((m14, n, t, m7))
for m14, n, t, m7 in sorted(lst, reverse=True):
    P(f"{n} | {t} | {m14:.1f} | {pois_le(t, m14)*100:.0f}% | {m7:.1f}")
P()
# 今日の広告費（19:45）
T = json.load(open('meta_today_1945_raw.json', encoding='utf-8'))['data']['data'].splitlines()[1:]
tot = sum(float(l.split(',')[1]) for l in T); clk = sum(float(l.split(',')[3]) for l in T)
P(f"■ 今日の広告費（0時〜19:45・Meta）{tot:,.0f}円・クリック {clk:,.0f}・1人呼ぶ値段 {tot/clk:.0f}円")
open('orders_drop_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
