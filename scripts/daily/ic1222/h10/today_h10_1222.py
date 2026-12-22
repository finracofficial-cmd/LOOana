# -*- coding: utf-8 -*-
# 12/22 11時 ユーザー「今の時点話をして、cpmがげんいん？昨日も今日は」
# 0〜10時台どうしで 12/01〜12/20（12/14 は Meta の障害の日なので除く）と 12/21・12/22 を並べ、
# 売上÷広告費 の差を 1,000回見せる値段（CPM）／押す割合／来訪÷クリック／買う割合／1注文の売上 に分ける。
import json, re, math, datetime, collections
W = '月火水木金土日'
M = collections.defaultdict(lambda: [0, 0, 0])
for l in json.load(open('meta_hourly_1201_1222_raw.json'))['data']['data'].splitlines():
    m = re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(.*)', l)
    if not m or int(m.group(2)) > 10: continue
    c, i, k = [float(x) if x != 'null' else 0 for x in m.group(3).split(',')]
    a = M[m.group(1)]; a[0] += c; a[1] += i; a[2] += k
J = json.load(open('shop_h10_raw.json'))['data']
S = {r['day']: r for r in J['s']['tableData']['rows']}; O = {r['day']: r for r in J['o']['tableData']['rows']}
R = {}
for d in sorted(M):
    c, i, k = M[d]; s, o = S[d], O[d]; v = int(s['sessions']); ca = int(s['sessions_with_cart_additions'])
    ch, cp = int(s['sessions_that_reached_checkout']), int(s['sessions_that_completed_checkout'])
    n = int(o['orders']); sales = float(o['gross_sales']) + float(o['discounts'])
    R[d] = dict(c=c, i=i, k=k, v=v, ca=ca, ch=ch, cp=cp, n=n, s=sales)
def agg(ds):
    t = collections.defaultdict(float)
    for d in ds:
        for x, y in R[d].items(): t[x] += y
    t['days'] = len(ds); return t
def line(name, t):
    D = t.get('days', 1) or 1
    return (f"{name}｜広告費/日 {t['c']/D:,.0f}｜1,000回 {t['c']/t['i']*1000:,.0f}円｜押す割合 {t['k']/t['i']:.2%}｜1人 {t['c']/t['k']:.0f}円｜来訪/日 {t['v']/D:.0f}"
            f"｜カート {t['ca']/t['v']:.2%}｜決済→完了 {t['cp']/t['ch']:.0%}｜注文/日 {t['n']/D:.1f}（来訪×3% {t['v']/D*.03:.1f}）｜注文/来訪 {t['n']/t['v']:.2%}｜売上÷広告費 {t['s']/t['c']:.2f}")
out = ['0〜10時台どうし（12/22 11:0x の取得）', '']
for d in R: out.append(line(f"{d[5:]}（{W[datetime.date.fromisoformat(d).weekday()]}）", dict(R[d], days=1)))
B = [d for d in R if d <= '2026-12-20' and d != '2026-12-14']
WKD = [d for d in B if datetime.date.fromisoformat(d).weekday() < 5]
sets = [('12/01〜12/20 の19日', B), ('うち平日', WKD), ('12/12〜12/20（8日）', [d for d in B if d >= '2026-12-12']), ('土日 12/19・20', ['2026-12-19', '2026-12-20'])]
out.append('')
for n, ds in sets: out.append(line(n, agg(ds)))
out += ['', '■ 位置（19日のうち、その日より小さい日の数）']
def f(d, x):
    r = R[d]; return dict(cpm=r['c']/r['i']*1000, ctr=r['k']/r['i'], cpc=r['c']/r['k'], cart=r['ca']/r['v'], cvr=r['n']/r['v'], roas=r['s']/r['c'], n=r['n'], v=r['v'], c=r['c'])[x]
for x, nm, F in [('cpm', '1,000回見せる値段', '{:,.0f}円'), ('ctr', '押す割合', '{:.2%}'), ('cpc', '1人呼ぶ値段', '{:.0f}円'), ('cart', 'カートに入れる割合', '{:.2%}'), ('cvr', '注文/来訪', '{:.2%}'), ('roas', '売上÷広告費', '{:.2f}'), ('v', '来訪', '{:.0f}'), ('c', '広告費', '{:,.0f}'), ('n', '注文', '{:.0f}')]:
    vals = sorted(f(d, x) for d in B)
    out.append(f"  {nm}: " + '｜'.join(f"{d[5:]} {F.format(f(d, x))}（{sum(v < f(d, x) for v in vals)}/{len(vals)}）" for d in ('2026-12-21', '2026-12-22')) + f"｜真ん中 {F.format(vals[len(vals)//2])}（{F.format(vals[0])}〜{F.format(vals[-1])}）")
out += ['', '■ 売上÷広告費 の差を分ける（比べる元＝12/01〜12/20 の19日の合計。対数で割り振り）']
base = agg(B)
def parts(t): return dict(cpm=t['i']/t['c'], ctr=t['k']/t['i'], land=t['v']/t['k'], cvr=t['n']/t['v'], aov=t['s']/t['n'])
pb = parts(base)
for d in ('2026-12-21', '2026-12-22'):
    p = parts(R[d]); tot = math.log((R[d]['s']/R[d]['c'])/(base['s']/base['c']))
    out.append(f"  {d[5:]}: 売上÷広告費 {R[d]['s']/R[d]['c']:.2f} ↔ {base['s']/base['c']:.2f}（×{math.exp(tot):.2f}）＝ " + ' × '.join(f"{nm} ×{p[x]/pb[x]:.2f}" for x, nm in [('cpm', '見せる値段の分'), ('ctr', '押す割合'), ('land', '来訪÷クリック'), ('cvr', '注文÷来訪'), ('aov', '1注文の売上')]))
    out.append('        下がりの割り振り: ' + '・'.join(f"{nm} {math.log(p[x]/pb[x])/tot:+.0%}" for x, nm in [('cpm', '見せる値段'), ('ctr', '押す割合'), ('land', '来訪÷クリック'), ('cvr', '買う割合'), ('aov', '1注文の売上')]))
def pois(k, m): return sum(math.exp(-m) * m**x / math.factorial(x) for x in range(k + 1))
for d in ('2026-12-21', '2026-12-22'):
    m1 = R[d]['v'] * base['n'] / base['v']
    out.append(f"  {d[5:]} 注文 {R[d]['n']} ↔ 来訪からの見込み {m1:.1f}（この数以下 {pois(R[d]['n'], m1):.0%}）｜カート {R[d]['ca']} ↔ {R[d]['v']*base['ca']/base['v']:.1f}（{pois(R[d]['ca'], R[d]['v']*base['ca']/base['v']):.0%}）")
# 同じ広告セットどうし
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in json.load(open('meta_adset_hourly_1215_1222_raw.json'))['data']['data'].splitlines()[1:]:
    m = re.match(r'\s*(\d{4}-\d\d-\d\d),(.*),"(\d\d):[^"]*",([^,]*),([^,]*),([^,]*)$', l)
    if not m: print('?', l[:80]); continue
    if int(m.group(3)) > 10: continue
    a = A[m.group(2).strip('"')][m.group(1)]
    for j, x in enumerate(m.groups()[3:]): a[j] += float(x) if x != 'null' else 0
P = [f'2026-12-{x}' for x in (15, 16, 17, 18, 19, 20)]
out += ['', '■ 同じ広告セットどうし（0〜10時台・12/15〜20 の6日 → 12/21 → 12/22）1,000回見せる値段｜押す割合｜1人呼ぶ値段']
rows = []
for n, D in A.items():
    b = [sum(D[d][j] for d in P if d in D) for j in range(3)]; y = D.get('2026-12-21', [0]*3); t = D.get('2026-12-22', [0]*3)
    if b[1] > 1000 and y[1] > 100 and t[1] > 100: rows.append((n, b, y, t))
rows.sort(key=lambda r: -r[3][0])
g = lambda a: f"{a[0]/a[1]*1000:,.0f}円・{a[2]/a[1]:.2%}・" + (f"{a[0]/a[2]:.0f}円" if a[2] else '—') + f"（{a[2]:.0f}クリック）"
for n, b, y, t in rows: out.append(f"  {n}: {g(b)} → {g(y)} → {g(t)}")
for nm, idx in (('12/21', 2), ('12/22', 3)):
    num = sum(r[idx][0] for r in rows); w = [(r[idx][1], r[1]) for r in rows]
    e_cost = sum(i * b[0] / b[1] for i, b in w); e_clk = sum(i * b[2] / b[1] for i, b in w); im = sum(r[idx][1] for r in rows); ck = sum(r[idx][2] for r in rows)
    out.append(f"  そろえると {nm}: 見せる値段 ×{num/e_cost:.2f}・押す割合 ×{ck/e_clk:.2f}・1人呼ぶ値段 ×{(num/ck)/(e_cost/e_clk):.2f}（広告セット {len(rows)}本）")
open('today_h10_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
