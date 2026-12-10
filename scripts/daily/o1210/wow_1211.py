# -*- coding: utf-8 -*-
"""12/11 定例: 12/10（と 12/04〜12/10 の7日・12/08〜12/10 の3日）の、同じキャンペーンどうしのクリック率・CPM・クリック1回を「同じ曜日の1週前」と比べ、
ふだんの揺れ（6/1 以降・セールを含まない窓 ↔ 同じ曜日の1週前。窓は重なり合う＝目安）のどこにあるかを見る。計算は ic1203/ctr2/sale_ctr_1203.py と同じ。
入力: ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json ＋ o1202/meta_camp_1201_1202_raw.txt（12/01）＋ o1203/meta_camp_1202_1203_raw.txt（12/02）＋ o1204/meta_camp_1203_1204_raw.txt（12/03）＋ o1205/meta_camp_1204_1205_raw.txt（12/04）＋ o1206/meta_camp_1205_1206_raw.txt（12/05）＋ o1207/meta_camp_1206_1207_raw.txt（12/06）＋ o1208/meta_camp_1207_1208_raw.txt（12/07）＋ o1209/meta_camp_1208_1209_raw.txt（12/08）＋ o1210/meta_camp_1209_1210_raw.txt（12/09 確定・12/10 暫定）。"""
import json, re, collections, datetime as dt, statistics as st
R = '/home/user/LOOana/'; W = R + 'scripts/daily/o1210/'
D = lambda x: dt.date.fromisoformat(x); sh = lambda d, k: (D(d) + dt.timedelta(k)).isoformat()
def span(a, b):
    o = []; k = 0
    while sh(a, k) <= b: o.append(sh(a, k)); k += 1
    return o
C = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
s = json.load(open(R + 'scripts/daily/ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json'))['data']['data'].split('\n')
n0 = int(re.match(r'\[(\d+)\]', s[0]).group(1)); k0 = 0
for l in s[1:]:
    l = l.strip()
    if not l: continue
    head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1)
    v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += 0.0 if k == 'null' else float(k); k0 += 1
assert k0 == n0
for f_, keep in (('scripts/daily/o1202/meta_camp_1201_1202_raw.txt', ('2026-12-01',)), ('scripts/daily/o1203/meta_camp_1202_1203_raw.txt', ('2026-12-02',)), ('scripts/daily/o1204/meta_camp_1203_1204_raw.txt', ('2026-12-03',)), ('scripts/daily/o1205/meta_camp_1204_1205_raw.txt', ('2026-12-04',)), ('scripts/daily/o1206/meta_camp_1205_1206_raw.txt', ('2026-12-05',)), ('scripts/daily/o1207/meta_camp_1206_1207_raw.txt', ('2026-12-06',)), ('scripts/daily/o1208/meta_camp_1207_1208_raw.txt', ('2026-12-07',)), ('scripts/daily/o1209/meta_camp_1208_1209_raw.txt', ('2026-12-08',)), ('scripts/daily/o1210/meta_camp_1209_1210_raw.txt', ('2026-12-09', '2026-12-10'))):
    for l in open(R + f_, encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        head, c, i, k, lpv, atc, pu = l.strip().rsplit(',', 6); d, camp = head.split(',', 1)
        if d not in keep: continue
        v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += float(k)
camps = sorted({c for c, _ in C}); ALLD = sorted({d for _, d in C})
def magg(ds, camp):
    t = [0.0, 0.0, 0.0]
    for d in ds:
        v = C.get((camp, d))
        if v: t[0] += v[0]; t[1] += v[1]; t[2] += v[2]
    return t
def cmp_(win):
    pre = [sh(d, -7) for d in win]; imp = cost = clk = pcost = pclk = 0.0; used = 0
    for c in camps:
        w = magg(win, c); p = magg(pre, c)
        if w[1] < 1500 or p[1] < 1500 or w[2] < 15 or p[2] < 15: continue
        used += 1; imp += w[1]; cost += w[0]; clk += w[2]; pcost += w[1] * p[0] / p[1]; pclk += w[1] * p[2] / p[1]
    if used < 3: return None
    return dict(used=used, ctr=(pclk / imp, clk / imp), cpm=(pcost / imp * 1000, cost / imp * 1000), cpc=(pcost / pclk, cost / clk))
sale_days = set()
for a, b in (('2026-03-04', '2026-03-10'), ('2026-06-04', '2026-06-10'), ('2026-07-07', '2026-07-13'), ('2026-09-04', '2026-09-10'), ('2026-10-13', '2026-10-19'), ('2026-11-27', '2026-12-11')): sale_days |= set(span(a, b))
out = []
def P(x=''): print(x); out.append(x)
assert ALLD[-1] == '2026-12-10'
def ordinary(L):
    xs = {'ctr': [], 'cpm': [], 'cpc': []}
    for a in ALLD:
        if a < '2026-06-01': continue
        win = [sh(a, i) for i in range(L)]; pre = [sh(d, -7) for d in win]
        if win[-1] > ALLD[-1] or any(x in sale_days for x in win + pre): continue
        r = cmp_(win)
        if r:
            for k in xs: xs[k].append(r[k][1] / r[k][0])
    return {k: sorted(v) for k, v in xs.items()}
P('■ 同じキャンペーンどうし「その期間 ÷ 同じ曜日の1週前」と、ふだんの窓（6/1 以降・セールを含まない）での位置')
for lab, win in (('12/10 の1日', ['2026-12-10']), ('12/08〜12/10 の3日', span('2026-12-08', '2026-12-10')), ('12/04〜12/10 の7日', span('2026-12-04', '2026-12-10'))):
    r = cmp_(win); o = ordinary(len(win)); n = len(o['ctr'])
    v = {k: r[k][1] / r[k][0] for k in ('ctr', 'cpm', 'cpc')}
    P(f"  {lab}（{r['used']}本）: クリック率 {r['ctr'][0]*100:.2f}% → {r['ctr'][1]*100:.2f}%（×{v['ctr']:.2f}・ふだんの {n}個の窓でこれ以下 {sum(1 for x in o['ctr'] if x <= v['ctr'])/n:.0%}）・CPM {r['cpm'][0]:,.0f} → {r['cpm'][1]:,.0f}（×{v['cpm']:.2f}・これ以上 {sum(1 for x in o['cpm'] if x >= v['cpm'])/n:.0%}）・クリック1回 {r['cpc'][0]:.0f} → {r['cpc'][1]:.0f}円（×{v['cpc']:.2f}・これ以上 {sum(1 for x in o['cpc'] if x >= v['cpc'])/n:.0%}）")
    q = lambda vv, p: vv[int(p * (len(vv) - 1))]
    P(f"      ふだんの窓: クリック率 10%点 ×{q(o['ctr'], .1):.2f}・中央値 ×{st.median(o['ctr']):.2f}・90%点 ×{q(o['ctr'], .9):.2f}｜CPM ×{q(o['cpm'], .1):.2f}・×{st.median(o['cpm']):.2f}・×{q(o['cpm'], .9):.2f}｜クリック1回 ×{q(o['cpc'], .1):.2f}・×{st.median(o['cpc']):.2f}・×{q(o['cpc'], .9):.2f}")
P('■ 1日ずつ（その日 ↔ 1週前の同じ曜日）')
for d in span('2026-11-25', '2026-12-10'):
    r = cmp_([d])
    P(f"  {d[5:]}（{'月火水木金土日'[D(d).weekday()]}）: クリック率 {r['ctr'][0]*100:.2f}% → {r['ctr'][1]*100:.2f}%（×{r['ctr'][1]/r['ctr'][0]:.2f}）・CPM ×{r['cpm'][1]/r['cpm'][0]:.2f}・クリック1回 {r['cpc'][0]:.0f} → {r['cpc'][1]:.0f}円（×{r['cpc'][1]/r['cpc'][0]:.2f}）・{r['used']}本")
P('■ 2週前の同じ曜日と（その期間 ÷ 14日前）')
def cmp14(win):
    pre = [sh(d, -14) for d in win]; imp = cost = clk = pcost = pclk = 0.0; used = 0
    for c in camps:
        w = magg(win, c); p = magg(pre, c)
        if w[1] < 1500 or p[1] < 1500 or w[2] < 15 or p[2] < 15: continue
        used += 1; imp += w[1]; cost += w[0]; clk += w[2]; pcost += w[1] * p[0] / p[1]; pclk += w[1] * p[2] / p[1]
    return used, (clk / imp) / (pclk / imp), (cost / imp) / (pcost / imp), (cost / clk) / (pcost / pclk)
for lab, win in (('12/10 の1日', ['2026-12-10']), ('12/08〜12/10 の3日', span('2026-12-08', '2026-12-10')), ('12/04〜12/10 の7日', span('2026-12-04', '2026-12-10'))):
    u, a_, b_, c_ = cmp14(win); P(f"  {lab}（{u}本）: クリック率 ×{a_:.2f}・CPM ×{b_:.2f}・クリック1回 ×{c_:.2f}")
open(W + 'wow_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
