# -*- coding: utf-8 -*-
"""12/22 昼 ユーザー「昨日の各商品毎の利益とか売上とか倍率とか7日倍率とかいろいろだしてくれ」
12/21 の広告費を 12/22 12時台の取り直し（確定に近い値）に直し、商品ごとに 注文・個数・売上・原価・広告費・利益・倍率・1人呼ぶ値段・7日の倍率・前の7日の倍率 を並べる。
売上・原価・個数は 12/22 朝の定例の集計（/tmp/rep1221w.pkl）、前の7日（12/08〜14）は /tmp/rep1214w.pkl。12/21 の注文数は 12:1x の取り直し（shop_prod_day_raw.json）。"""
import pickle, json, re, collections
d = pickle.load(open('/tmp/rep1221w.pkl', 'rb')); p = pickle.load(open('/tmp/rep1214w.pkl', 'rb'))
raw = json.load(open('meta_ad_1220_1222_raw.json'))['data']['data'].splitlines()[1:]
import csv
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0, 0]))   # day -> campaign -> cost, imp, clk, atc, pur
AD = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0]))
f = lambda x: 0 if x in ('null', '') else float(x)
for r in csv.reader([l.strip() for l in raw]):
    day, camp, adset, ad, aid, cost, imp, clk, v3, atc, pur = r
    a = A[day][camp]
    for i, x in enumerate((cost, imp, clk, atc, pur)): a[i] += f(x)
    b = AD[day][(adset, ad)]
    for i, x in enumerate((cost, imp, clk, v3, atc, pur)): b[i] += f(x)
short = lambda c: re.sub(r'\s*[vV]\d+(-\d+)?$', '', c).strip()
M = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '高見えレザードアポケットv2': '高見えレザードアポケット', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム'}
ad21 = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for c, v in A['2026-12-21'].items():
    n = M.get(c, short(c))
    for i in range(5): ad21[n][i] += v[i]
tot21 = sum(v[0] for v in ad21.values())
old = d['ACCT1']; cat_new = ad21['カタログ全部（テスト）'][0]
print('12/21 広告費: 朝の暫定', old, '→ 取り直し', tot21, '差', tot21 - old)
# 12/21 の注文数・売上（取り直し）
S = json.load(open('shop_prod_day_raw.json'))['data']['pn']['tableData']['rows']
nm = lambda t: re.sub(r'【[^】]*】', '', t or '').replace('LOOTY', '').strip()
ords = {}; gross = {}
for r in S:
    if r['day'] == '2026-12-21' and r['product_title'] and 'VIP' not in r['product_title']:
        ords[nm(r['product_title'])] = int(r['orders']); gross[nm(r['product_title'])] = (int(float(r['gross_sales'])) + int(float(r['discounts'])), int(r['net_items_sold']))
for n, (g, q) in gross.items():
    assert round(d['N1'].get(n, 0)) == g and d['Q1'].get(n, 0) == q, (n, g, q, d['N1'].get(n), d['Q1'].get(n))
rows = []
names = set(d['N1']) | {n for n, v in ad21.items() if v[0] and n != 'カタログ全部（テスト）'}
P7 = 7
for n in names:
    s = d['N1'].get(n, 0); k = d['K1'].get(n, 0); a = ad21.get(n, [0] * 5)
    s7, k7, a7 = d['N7'].get(n, 0), d['K7'].get(n, 0), d['A7'].get(n, 0) + (a[0] - d['A1'].get(n, 0))
    sp, kp, ap = p['N7'].get(n, 0), p['K7'].get(n, 0), p['A7'].get(n, 0)
    rows.append(dict(n=n, o=ords.get(n, 0), q=d['Q1'].get(n, 0), s=s, k=k, a=a[0], pr=s - k - a[0], m=(s - k) / a[0] if a[0] else None, clk=a[2], cpc=a[0] / a[2] if a[2] else None,
                     m7=(s7 - k7) / a7 if a7 else None, p7=(s7 - k7 - a7) / 7, s7=s7, q7=d['Q7'].get(n, 0), a7=a7, mp=(sp - kp) / ap if ap else None, pp=(sp - kp - ap) / 7))
rows.sort(key=lambda r: -r['pr'])
fm = lambda x: '—' if x is None else f'{x:.2f}'
out = []; O = out.append
O('■ 12/21（月・終日。広告費は 12/22 12時台の取り直し）: 商品｜注文｜個数｜売上（値引後）｜原価｜広告費｜利益｜倍率｜1人呼ぶ値段｜7日（12/15〜21）の倍率・利益/日・個数・売上｜前の7日（12/08〜14）の倍率・利益/日')
for r in rows:
    O(f"  {r['n']}｜{r['o']}｜{r['q']}｜{r['s']:,.0f}｜{r['k']:,.0f}｜{r['a']:,.0f}｜{r['pr']:+,.0f}｜{fm(r['m'])}｜{('%.0f円' % r['cpc']) if r['cpc'] else '—'}｜{fm(r['m7'])}・{r['p7']:+,.0f}・{r['q7']}・{r['s7']:,.0f}｜{fm(r['mp'])}・{r['pp']:+,.0f}")
SS = sum(r['s'] for r in rows); KK = sum(r['k'] for r in rows); AA = sum(r['a'] for r in rows) + cat_new
O(f"  カタログ全部（テスト）｜広告費 {cat_new:,.0f}（売上は上の商品の行に入っている。印つき 4注文・売上 28,273・原価 7,350 → 倍率 {(28273-7350)/cat_new:.2f}・{28273-7350-cat_new:+,.0f}｜7日 1.94）")
prof = SS - KK - AA
O(f"  店の合計｜{sum(r['q'] for r in rows)}個｜{SS:,.0f}｜{KK:,.0f}｜{AA:,.0f}｜{prof:+,.0f}（{prof/SS:.1%}）｜{(SS-KK)/AA:.2f}")
assert abs(AA - tot21) < 1
noad = [r for r in rows if not r['a']]
O(f"  広告を出していない商品: {len(noad)}種・売上 {sum(r['s'] for r in noad):,.0f}・粗利 {sum(r['pr'] for r in noad):+,.0f}")
t7 = sum(d['N7'].values()) - sum(d['K7'].values()) - d['ACCT7'] - (tot21 - old)
O(f"  7日（12/15〜21）: 売上 {sum(d['N7'].values()):,.0f}（{sum(d['N7'].values())/7:,.0f}/日）・利益 {t7:,.0f}（{t7/7:,.0f}/日）・倍率 {(sum(d['N7'].values())-sum(d['K7'].values()))/(d['ACCT7']+tot21-old):.3f}")
tp = sum(p['N7'].values()) - sum(p['K7'].values()) - p['ACCT7']
O(f"  前の7日（12/08〜14）: 売上 {sum(p['N7'].values()):,.0f}（{sum(p['N7'].values())/7:,.0f}/日）・利益 {tp:,.0f}（{tp/7:,.0f}/日）・倍率 {(sum(p['N7'].values())-sum(p['K7'].values()))/p['ACCT7']:.3f}")
O(''); O('■ 広告セット・広告ごと（12/20 → 12/21 → 12/22 12時台まで）: 広告費｜表示｜クリック（クリック率）｜1人呼ぶ値段｜カート（Meta）｜購入（Meta）')
keys = sorted({k for dd in AD.values() for k in dd}, key=lambda k: -AD['2026-12-21'][k][0])
for k in keys:
    t = []
    for day in ('2026-12-20', '2026-12-21', '2026-12-22'):
        c, i, l, v, at, pu = AD[day][k]
        t.append(f"{c:,.0f}・{l:.0f}クリック（{l/i:.2%}）・{c/l:.0f}円・カート{at:.0f}・購入{pu:.0f}" if l else f"{c:,.0f}・0クリック")
    O(f"  {k[0]} {k[1]}: " + ' → '.join(t))
open('prod_table_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
