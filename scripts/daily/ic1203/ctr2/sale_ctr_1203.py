# -*- coding: utf-8 -*-
"""12/03 ユーザー「クリック率どうすれば改善するんかな。テコ入れする必要あるのある？セールのせいかな？」
過去の大型セールの「先行の日」「本セールの日」に、同じキャンペーンどうしのクリック率・CPM・クリック1回が、同じ曜日の1週前と比べてどうだったか。
ふだんの揺れは、セールを含まない3日の窓 ↔ 同じ曜日の1週前（窓は重なり合う＝目安）。
入力: ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json ＋ o1202/meta_camp_1201_1202_raw.txt（12/02 は暫定）。セールの日程は外の情報（ic1201/cpmsale/web_sales_1201.txt）。"""
import json, re, collections, datetime as dt, statistics as st
R = '/home/user/LOOana/'; W = R + 'scripts/daily/ic1203/ctr2/'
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
for l in open(R + 'scripts/daily/o1202/meta_camp_1201_1202_raw.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    head, c, i, k, lpv, atc, pu = l.strip().rsplit(',', 6); d, camp = head.split(',', 1)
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
SALES = [('楽天スーパーSALE 6月 最初の3日', '2026-06-04', '2026-06-06'), ('楽天スーパーSALE 6月 残りの4日', '2026-06-07', '2026-06-10'),
         ('Amazon プライムデー 先行', '2026-07-07', '2026-07-09'), ('Amazon プライムデー 本セール', '2026-07-10', '2026-07-13'),
         ('楽天スーパーSALE 9月 最初の3日', '2026-09-04', '2026-09-06'), ('楽天スーパーSALE 9月 残りの4日', '2026-09-07', '2026-09-10'),
         ('Amazon プライム感謝祭 先行', '2026-10-13', '2026-10-15'), ('Amazon プライム感謝祭 本セール', '2026-10-16', '2026-10-19'),
         ('Amazon ブラックフライデー 先行', '2026-11-27', '2026-11-29'), ('Amazon ブラックフライデー 本セール（12/02 まで）', '2026-11-30', '2026-12-02')]
sale_days = set()
for a, b in (('2026-03-04', '2026-03-10'), ('2026-06-04', '2026-06-10'), ('2026-07-07', '2026-07-13'), ('2026-09-04', '2026-09-10'), ('2026-10-13', '2026-10-19'), ('2026-11-27', '2026-12-07')): sale_days |= set(span(a, b))
out = []
def P(x=''): print(x); out.append(x)
P('■ ① セールの日 ↔ 同じ曜日の1週前（同じキャンペーンどうし・セールの日の表示の割合でそろえた）')
for nm, a, b in SALES:
    r = cmp_(span(a, b))
    P(f"  {nm}（{a[5:]}〜{b[5:]}・{r['used']}本）: クリック率 {r['ctr'][0]*100:.2f}% → {r['ctr'][1]*100:.2f}%（×{r['ctr'][1]/r['ctr'][0]:.2f}）・CPM {r['cpm'][0]:,.0f} → {r['cpm'][1]:,.0f}（×{r['cpm'][1]/r['cpm'][0]:.2f}）・クリック1回 {r['cpc'][0]:.0f} → {r['cpc'][1]:.0f}円（×{r['cpc'][1]/r['cpc'][0]:.2f}）")
P()
P('■ ② ふだんの揺れ（セールを含まない窓 ↔ 同じ曜日の1週前。6/1 以降・窓は1日ずつずらしたもの＝目安）')
for L in (3, 4):
    xs = []; cs = []
    for a in ALLD:
        if a < '2026-06-01': continue
        win = [sh(a, i) for i in range(L)]; pre = [sh(d, -7) for d in win]
        if win[-1] > ALLD[-1] or any(x in sale_days for x in win + pre): continue
        r = cmp_(win)
        if r: xs.append(r['ctr'][1] / r['ctr'][0]); cs.append(r['cpm'][1] / r['cpm'][0])
    xs.sort(); cs.sort(); q = lambda v, p: v[int(p * (len(v) - 1))]
    P(f"  {L}日の窓 {len(xs)}個: クリック率 10%点 ×{q(xs, .1):.2f}・中央値 ×{st.median(xs):.2f}・90%点 ×{q(xs, .9):.2f}・最小 ×{xs[0]:.2f}｜CPM 10%点 ×{q(cs, .1):.2f}・中央値 ×{st.median(cs):.2f}・90%点 ×{q(cs, .9):.2f}")
    for nm, a, b in SALES:
        if len(span(a, b)) != L: continue
        r = cmp_(span(a, b)); v = r['ctr'][1] / r['ctr'][0]
        P(f"    {nm}: クリック率 ×{v:.2f} → ふだんの窓でこれ以下は {sum(1 for x in xs if x <= v)/len(xs)*100:.0f}%")
P()
P('■ ③ 1日ずつ: 11/25〜12/02 の同じキャンペーンどうし（その日 ↔ 1週前の同じ曜日）')
for d in span('2026-11-25', '2026-12-02'):
    r = cmp_([d])
    P(f"  {d[5:]}（{'月火水木金土日'[D(d).weekday()]}）: クリック率 {r['ctr'][0]*100:.2f}% → {r['ctr'][1]*100:.2f}%（×{r['ctr'][1]/r['ctr'][0]:.2f}）・CPM ×{r['cpm'][1]/r['cpm'][0]:.2f}・クリック1回 {r['cpc'][0]:.0f} → {r['cpc'][1]:.0f}円（×{r['cpc'][1]/r['cpc'][0]:.2f}）・{r['used']}本")
open(W + 'sale_ctr_1203.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# ---- ④ ブラックフライデー本セールの3日（11/30〜12/02）の CPM・クリック1回は、ふだんの3日の窓のどこか
out = open(W + 'sale_ctr_1203.txt', encoding='utf-8').read().rstrip('\n').split('\n')
xs = {'ctr': [], 'cpm': [], 'cpc': []}
for a in ALLD:
    if a < '2026-06-01': continue
    win = [sh(a, i) for i in range(3)]; pre = [sh(d, -7) for d in win]
    if win[-1] > ALLD[-1] or any(x in sale_days for x in win + pre): continue
    r = cmp_(win)
    if r:
        for k in xs: xs[k].append(r[k][1] / r[k][0])
P()
P('■ ④ 11/30〜12/02 ↔ 同じ曜日の1週前（11/23〜25）を、ふだんの3日の窓（113個）と比べる')
r = cmp_(span('2026-11-30', '2026-12-02'))
for k, lab in (('ctr', 'クリック率'), ('cpm', 'CPM'), ('cpc', 'クリック1回の値段')):
    v = r[k][1] / r[k][0]; s_ = sorted(xs[k])
    P(f"  {lab}: ×{v:.2f}｜ふだん 10%点 ×{s_[int(.1*(len(s_)-1))]:.2f}・中央値 ×{st.median(s_):.2f}・90%点 ×{s_[int(.9*(len(s_)-1))]:.2f}・最大 ×{s_[-1]:.2f}｜これ以下は {sum(1 for x in s_ if x <= v)/len(s_)*100:.0f}%・これ以上は {sum(1 for x in s_ if x >= v)/len(s_)*100:.0f}%")
# 先行の3日（11/27〜29）のクリック率の高さ
r2 = cmp_(span('2026-11-27', '2026-11-29')); v2 = r2['ctr'][1] / r2['ctr'][0]; s_ = sorted(xs['ctr'])
P(f"  （参考）先行の3日（11/27〜29）のクリック率 ×{v2:.2f} → ふだんの窓でこれ以上は {sum(1 for x in s_ if x >= v2)/len(s_)*100:.0f}%＝今朝の「直近3日 ÷ 前7日 −12%」の前7日には、この高い3日が入っていた")
# 2週前（11/16〜18）と比べた場合
def cmp2(win, k):
    pre = [sh(d, -k) for d in win]; imp = clk = pclk = cost = pcost = 0.0; used = 0
    for c in camps:
        w = magg(win, c); p = magg(pre, c)
        if w[1] < 1500 or p[1] < 1500 or w[2] < 15 or p[2] < 15: continue
        used += 1; imp += w[1]; clk += w[2]; cost += w[0]; pclk += w[1] * p[2] / p[1]; pcost += w[1] * p[0] / p[1]
    return used, pclk / imp, clk / imp, pcost / imp * 1000, cost / imp * 1000
u, a_, b_, c_, d_ = cmp2(span('2026-11-30', '2026-12-02'), 14)
P(f"  2週前の同じ曜日（11/16〜18）と比べると（{u}本）: クリック率 {a_*100:.2f}% → {b_*100:.2f}%（×{b_/a_:.2f}）・CPM {c_:,.0f} → {d_:,.0f}（×{d_/c_:.2f}）")
open(W + 'sale_ctr_1203.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
