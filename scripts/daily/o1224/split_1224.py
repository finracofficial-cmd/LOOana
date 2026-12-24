# -*- coding: utf-8 -*-
"""12/25 ユーザー「昼までと以後で分けて出してみて」: 12/24（終日）を 0〜11時台 と 12〜23時台 に分ける。
①店の損益と CPM・CTR・1人・カート率・CVR（12月の平日15日の同じ時間と比べる）②商品ごと ③広告セットごと（印つきの注文）
入力: fafp_1223_1224_raw.json（hp・hu・hs・hd）・meta_adset_hour_1224_raw.json・ic1224/h19b の 12/01〜 の時間別・/tmp/rep1224w.pkl（原価）。12/24 の広告費は暫定"""
import json, csv, re, math, datetime, pickle, collections, os
os.chdir('/home/user/LOOana'); D = 'scripts/daily/o1224/'; H = 'scripts/daily/ic1223/h19b/'; T = '2026-12-24'
out = []; P = out.append
F = json.load(open(D + 'fafp_1223_1224_raw.json'))['data']; rows = lambda k: F[k]['tableData']['rows']
W = pickle.load(open('/tmp/rep1224w.pkl', 'rb')); COST = W['COST']
nm = lambda x: re.sub(r'【[^】]*】', '', x).replace('LOOTY', '').strip()
def cost(z, v):
    if z == '優先配送': return 0
    if z == 'ナノガラス脱毛パッド': return 740 if ('ブラック' in v or 'ピンク' in v) else 757
    if z == 'アーチフィット逆ヒールサンダル': return 1192   # 23.0〜23.5cm
    return COST[z]
def goods(rs, a, b, key=lambda r, z: z):
    G = collections.defaultdict(lambda: [0, 0, 0., 0.])
    for r in rs:
        if not r['product_title'] or not a <= int(r['hour_of_day']) < b: continue
        z = nm(r['product_title'])
        if 'VIP' in z: continue
        v = r['product_variant_title'] or ''; u = int(r['net_items_sold']); k = key(r, z)
        G[k][0] += int(r['orders']); G[k][1] += u; G[k][2] += float(r['gross_sales']) + float(r['discounts']); G[k][3] += u * cost(z, v)
    return G
num = lambda x: 0 if x.strip() == 'null' else float(x)
MH = collections.defaultdict(lambda: [0., 0., 0.])   # (campaign, adset, hour)
for l in json.load(open(D + 'meta_adset_hour_1224_raw.json'))['data']['data'].split('\n')[1:]:
    if not l.strip(): continue
    r = [c.strip() for c in next(csv.reader([l.strip()]))]
    assert r[0] == T and len(r) == 7, r
    for i in range(3): MH[(r[1], r[2], int(r[3][:2]))][i] += num(r[4 + i])
tot = sum(v[0] for v in MH.values()); assert round(tot) == 136101, tot
O = {}
for r in json.load(open(H + 'shop_oh_1201_1223_raw.json'))['data'].values():
    for x in r['tableData']['rows']:
        if x['day'] and x['day'] != T: O[(x['day'], int(x['hour_of_day']))] = (int(x['orders']), float(x['gross_sales']) + float(x['discounts']))
OH = {int(r['hour_of_day']): (int(r['orders']), float(r['gross_sales']) + float(r['discounts'])) for r in json.load(open(D + 'hourly_sales_1224_raw.json')).get('rows', []) if (r.get('day') or T) == T and 'hour_of_day' in r} if False else {}
SS = {(r['date'], int(r['hour'])): [int(r[k]) for k in ('visits', 'cart', 'checkout', 'buy')] for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv'))}
M = {}
for l in json.load(open(H + 'meta_hour_1201_1223_raw.json'))['data']['data'].split('\n')[1:]:
    m = re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)', l)
    if m and m[1] != T: M[(m[1], int(m[2]))] = [num(x) for x in m[3].split(',')][:3]
for (c, a, h), v in MH.items(): M[(T, h)] = [x + y for x, y in zip(M.get((T, h), [0, 0, 0]), v)]
WD = [f'2026-12-{d:02d}' for d in range(1, 24) if d != 14 and datetime.date(2026, 12, d).weekday() < 5]; n = len(WD)
le = lambda k, m: sum(math.exp(-m + i * math.log(m) - math.lgamma(i + 1)) for i in range(k + 1))
S = lambda X, ds, hr, i: sum(X.get((d, h), [0] * 4)[i] for d in ds for h in hr)
# 注文の数（時間ごと）
sys_o = {}
fo = json.load(open(D + 'hourly_sales_1224_raw.json')); fr = fo['rows'] if 'rows' in fo else fo['data']['rows']
C = [c['name'] if isinstance(c, dict) else c for c in (fo.get('columns') or fo['data']['columns'])]
for r in fr:
    r = r if isinstance(r, dict) else dict(zip(C, r))
    hk = [k for k in r if 'hour' in k][0]; hv = str(r[hk]); hh = int(hv) if len(hv) <= 2 else int(hv[11:13])
    if 'day' in r and r['day'] and str(r['day'])[:10] != T: continue
    if len(hv) > 2 and hv[:10] != T: continue
    sys_o[hh] = (int(r['orders']), float(r['gross_sales']) + float(r.get('discounts') or 0))
assert sum(v[0] for v in sys_o.values()) == 45, sum(v[0] for v in sys_o.values())
for h, v in sys_o.items(): O[(T, h)] = v
PT = (('0〜11時台（昼まで）', 0, 12), ('12〜23時台（昼から）', 12, 24), ('1日', 0, 24))
P('① 時間｜注文｜個数｜売上（値引後）｜粗利｜広告費｜倍率｜利益｜1件売る広告費｜1注文の粗利')
for lb, a, b in PT:
    G = goods(rows('hp'), a, b); sl = sum(v[2] for v in G.values()); gp = sum(v[2] - v[3] for v in G.values()); u = sum(v[1] for z, v in G.items() if z != '優先配送')
    N = S(O, [T], range(a, b), 0); c = S(M, [T], range(a, b), 0); assert round(sl) == round(S(O, [T], range(a, b), 1)), (lb, sl, S(O, [T], range(a, b), 1))
    P(f'  {lb}｜{N}｜{u}｜{sl:,.0f}｜{gp:,.0f}｜{c:,.0f}｜{gp/c:.2f}｜{gp-c:+,.0f}｜{c/N:,.0f}｜{gp/N:,.0f}')
    if b - a == 24: assert abs(gp - c - 37515) < 2, gp - c
P(f'② 12月の平日{n}日の同じ時間と比べる（かっこ内＝平日の平均）')
for lb, a, b in PT:
    hr = range(a, b); v, c, k, by = [S(SS, [T], hr, i) for i in range(4)]; V, Ca, K, By = [S(SS, WD, hr, i) for i in range(4)]
    N, NW = S(O, [T], hr, 0), S(O, WD, hr, 0); e = v * NW / V; m1 = [S(M, [T], hr, i) for i in range(3)]; mw = [S(M, WD, hr, i) for i in range(3)]
    pr = sorted((sum(O.get((d, h), (0, 0))[1] for h in hr) * .736 - sum(M.get((d, h), [0] * 3)[0] for h in hr), d[5:]) for d in WD); td = S(O, [T], hr, 1) * .736 - m1[0]
    P(f'  {lb}: 来た人 {v}（{V/n:.0f}）｜カート {c/v:.2%}（{Ca/V:.2%}）｜カートのあと {by/c:.0%}（{By/Ca:.0%}）｜CVR {by/v:.2%}（{By/V:.2%}）｜注文 {N}（{NW/n:.1f}・今日の人数からの見込み {e:.1f}・この数以下 {le(N, e):.0%}）')
    P(f'      広告費 {m1[0]:,.0f}（{mw[0]/n:,.0f}）｜CPM {1000*m1[0]/m1[1]:,.0f}（{1000*mw[0]/mw[1]:,.0f}）｜CTR {m1[2]/m1[1]:.2%}（{mw[2]/mw[1]:.2%}）｜1人 {m1[0]/m1[2]:.0f}円（{mw[0]/mw[2]:.0f}）｜倍率の目安 {S(O,[T],hr,1)*.736/m1[0]:.2f}（{S(O,WD,hr,1)*.736/mw[0]:.2f}）｜利益の目安 {td:+,.0f}（{sum(x for x,_ in pr)/n:+,.0f}・今日より低い日 {sum(x<td for x,_ in pr)}/{n}）')
P('③ 商品｜昼まで: 個数・広告費・倍率・利益｜昼から: 個数・広告費・倍率・利益｜1日の利益')
base = lambda c: re.sub(r'\s*[vV]\d+$', '', c).strip()
CP = collections.defaultdict(lambda: [0., 0.])
for (c, a, h), v in MH.items(): CP[base(c)][h >= 12] += v[0]
GA, GB = goods(rows('hp'), 0, 12), goods(rows('hp'), 12, 24); f = lambda G, z: G[z][2] - G[z][3] if z in G else 0
def cell(G, z, c): g = f(G, z); return f"{G[z][1] if z in G else 0}個・{c:,.0f}・{(f'{g/c:.2f}' if c else '—')}・{g-c:+,.0f}"
for z in sorted(set(CP) | set(GA) | set(GB), key=lambda z: -(f(GA, z) + f(GB, z) - sum(CP[z]))):
    P(f'  {z}｜{cell(GA, z, CP[z][0])}｜{cell(GB, z, CP[z][1])}｜{f(GA, z)+f(GB, z)-sum(CP[z]):+,.0f}')
P('④ 広告セット（印つきの注文だけ）｜昼まで: 広告費・1人・注文・倍率｜昼から: 広告費・1人・注文・倍率')
# 広告ID → 広告セット
info = {}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')): info[r['ad_id']] = (r['campaign'], r['adset'])
AL = {'52575817432012': '52550574687012', '52575817434812': '52550574687012'}
def ks(r, z):
    a = AL.get(r['order_utm_content'], r['order_utm_content'])
    if r['order_utm_campaign'] == '6966272711008': return ('カタログ全部（テスト）', 'カタログ全部（テスト）')
    return info.get(a, ('（印なし・ほか）', a or 'なし'))
UA, UB = goods(rows('hu'), 0, 12, ks), goods(rows('hu'), 12, 24, ks)
AS = collections.defaultdict(lambda: [[0., 0., 0.], [0., 0., 0.]])
for (c, a, h), v in MH.items(): AS[(c, a)][h >= 12] = [x + y for x, y in zip(AS[(c, a)][h >= 12], v)]
keys = {k[1]: k for k in AS}
for k in sorted(AS, key=lambda k: -(AS[k][0][0] + AS[k][1][0])):
    L = []
    for i, U in enumerate((UA, UB)):
        c = AS[k][i]; g = [v for kk, v in U.items() if kk[1] == k[1]]; o = sum(x[0] for x in g); gp = sum(x[2] - x[3] for x in g)
        L.append(f"{c[0]:,.0f}・{(f'{c[0]/c[2]:.0f}円' if c[2] else '—')}・{o}件・{(f'{gp/c[0]:.2f}' if c[0] else '—')}")
    P(f'  {k[1]}｜{L[0]}｜{L[1]}')
rest = [(kk, v[0]) for U in (UA, UB) for kk, v in U.items() if kk[1] not in keys and v[0]]
P(f'  広告セットに当たらない印: {rest}')
open(D + 'split_1224.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
