# -*- coding: utf-8 -*-
"""12/25 17時台 ユーザー「クリスマス当日こんなたかいんだねｗＣＰＭ高いのに今日のパフォーマンスは検討してるね。」: 全商品（途中・0時〜17:15）と平日の同じ時間との比べ・止める線・カタログ"""
import json, re, pickle, collections, csv, datetime, math
le = lambda k, m: sum(math.exp(-m) * m**i / math.factorial(i) for i in range(k + 1))
C = dict(pickle.load(open('/tmp/rep1224w.pkl', 'rb'))['COST']); C['ナノガラス脱毛パッド'] = 749
S = json.load(open('shop_1717_raw.json'))['data']
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
A = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in S['pz']['tableData']['rows']:
    t = r['product_title']
    if not t or 'VIP' in t: continue
    n = nm(t); q = int(r['net_items_sold']); g = float(r['gross_sales']) + float(r['discounts']); c = C.get(n)
    a = A[n]; a[0] += int(r['orders']); a[1] += q; a[2] += g
    if not isinstance(c, (int, float)): print('原価は割合で置いた', n, c); a[3] += g * .7
    else: a[3] += g - q * c
M = collections.defaultdict(lambda: [0, 0, 0]); AD = {}
for l in json.load(open('meta_ad_1717_raw.json'))['data']['data'].split('\n')[1:]:
    p = [x.strip().strip('"') for x in l.strip().split(',')]
    if len(p) < 8: continue
    n = re.sub(r'\s*[vV]\d.*$', '', p[0]).strip(); f = [0 if x == 'null' else float(x) for x in p[4:8]]
    for i in range(3): M[n][i] += f[i]
    AD[p[3]] = (p[1] + ' ' + p[2], *f)
tot = S['tz']['tableData']['rows'][0]; ts = float(tot['gross_sales']) + float(tot['discounts'])
assert abs(sum(a[2] for a in A.values()) - ts) < 1
gp = sum(a[3] for a in A.values()); ad = sum(m[0] for m in M.values())
out = [f"0時〜17:15 注文 {tot['orders']}・売上 {ts:,.0f}・粗利 {gp:,.0f}・広告費 {ad:,.0f}・倍率 {gp/ad:.2f}・利益 {gp-ad:+,.0f}・1人 {ad/sum(m[2] for m in M.values()):.0f}円", '商品｜注文｜個数｜売上｜広告費｜倍率｜利益｜1人呼ぶ値段']
for n in sorted(set(A) | set(M), key=lambda n: -(A[n][3] - M[n][0])):
    a, m = A[n], M[n]
    out.append(f"{n}｜{a[0]}｜{a[1]}｜{a[2]:,.0f}｜{m[0]:,.0f}｜{(a[3]/m[0] if m[0] else 0):.2f}｜{a[3]-m[0]:+,.0f}｜{(m[0]/m[2] if m[2] else 0):.0f}")
cz = {(r['order_utm_campaign'], r['order_utm_content']): (int(r['orders']), float(r['gross_sales']) + float(r['discounts'])) for r in S['cz']['tableData']['rows']}
k = cz[('6966272711008', 'Facebook_UA')]; cm = M['カタログ全部（テスト）'][0]
out.append(f"カタログの印つき {k[0]}注文・{k[1]:,.0f}円・広告費 {cm:,.0f}・倍率の目安（粗利率73%） {k[1]*.73/cm:.2f}")
out.append('広告ごと: 広告｜広告費｜クリック｜1人｜CTR｜3秒｜見た人が押す｜印つき注文')
T = collections.Counter()
for (c, u), v in cz.items(): T[u] += v[0]
T['52550574687012'] = T['52575817432012'] + T['52575817434812']
for i, (n, co, im, ck, v3) in sorted(AD.items(), key=lambda x: -x[1][1]):
    if im: out.append(f"{n}｜{co:,.0f}｜{ck:.0f}｜{co/ck if ck else 0:.0f}｜{ck/im:.2%}｜{v3/im:.0%}｜{ck/v3 if v3 else 0:.1%}｜{T.get(i, 0)}")
# 平日の同じ時間（12/01〜12/24 の平日・12/14 を除く）
B = collections.defaultdict(lambda: [0]*4)
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_sessions_hour.csv')):
    d = datetime.date.fromisoformat(r['date'])
    if d >= datetime.date(2026, 12, 1) and d.weekday() < 5 and r['date'] != '2026-12-14':
        for i, x in enumerate(('visits', 'cart', 'checkout', 'buy')): B[int(r['hour'])][i] += int(r[x])
H = {int(r['hour_of_day']): [int(r[x]) for x in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')] for r in S['hz']['tableData']['rows']}
for lab, lo, hi in (('0〜11時', 0, 11), ('12〜16時', 12, 16), ('0〜16時', 0, 16)):
    t = [sum(H[h][i] for h in range(lo, hi+1)) for i in range(4)]; b = [sum(B[h][i] for h in range(lo, hi+1)) for i in range(4)]
    e = t[0]*b[3]/b[0]; ec = t[0]*b[1]/b[0]
    out.append(f"{lab} 来訪 {t[0]}・カート {t[1]}（{t[1]/t[0]:.2%}｜平日 {b[1]/b[0]:.2%}・見込み {ec:.1f}）・買った {t[3]}（CVR {t[3]/t[0]:.2%}｜{b[3]/b[0]:.2%}・見込み {e:.1f}・この数以下 {le(t[3], e):.0%}・以上 {1-le(t[3]-1, e):.0%}）")
open('all_1717.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
