# -*- coding: utf-8 -*-
"""12/01 ユーザー「過去のセールではどうだったんだけ？／日本だとどうなの？cpmこの時期」
LOOTY の Meta（キャンペーン×日・2026-02-01〜11-30・meta_camp_daily_0201_1130_raw.json）で、日本の大きなセールの期間の CPM・クリック1回を
「その直前の7日」と同じキャンペーンどうしで比べる（セールの期間の表示の割合でそろえる＝商品の入れ替わりの分を除く）。
セールの日程は外の情報（web_sales_1201.txt）。ふだんの揺れは、セールでない7日（どの日から始めても）を同じやり方で比べた分布。
売上÷広告費は Shopify の商品別売上（gross−値引）の合計 ÷ Meta 広告費（data/daily・6/29〜）。"""
import json, re, math, csv, statistics as st, datetime as dt
from collections import defaultdict
W = '/home/user/LOOana/scripts/daily/ic1201/cpmsale/'
s = json.load(open(W + 'meta_camp_daily_0201_1130_raw.json'))['data']['data'].split('\n')
hdr = re.match(r'\[(\d+)\]\{(.*)\}:', s[0]); n = int(hdr.group(1))
C = defaultdict(lambda: [0.0, 0.0, 0.0])    # (camp, date) -> cost, imp, clicks
rows = 0
for l in s[1:]:
    l = l.strip()
    if not l: continue
    head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1)
    v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += 0.0 if k == 'null' else float(k); rows += 1
assert rows == n, (rows, n)
D = lambda x: dt.date.fromisoformat(x)
day = lambda a, k: (D(a) + dt.timedelta(k)).isoformat()
camps = sorted({c for c, _ in C})
def agg(ds, camp=None):
    t = [0.0, 0.0, 0.0]
    for c in ([camp] if camp else camps):
        for d in ds:
            v = C.get((c, d))
            if v: t[0] += v[0]; t[1] += v[1]; t[2] += v[2]
    return t
def compare(win, pre):
    """同じキャンペーンどうし: 前の CPM を セール期間の表示の割合で重みづけ（両方に表示が 2,000 以上あるキャンペーン）"""
    nf = df = nb = db = 0.0; kf = kb = 0.0; used = 0
    for c in camps:
        w = agg(win, c); p = agg(pre, c)
        if w[1] < 2000 or p[1] < 2000 or w[2] < 20 or p[2] < 20: continue
        used += 1
        nf += w[1] * (p[0] / p[1]); df += w[1]          # 前の CPM × セールの表示
        nb += w[0]; db += w[1]                           # セールの実際
        kf += w[2] * (p[0] / p[2]); kb += w[2]           # 前のクリック1回 × セールのクリック
    if not used: return None
    cpm_ratio = (nb / db) / (nf / df); cpc_ratio = (nb / kb) / (kf / kb)
    return cpm_ratio, cpc_ratio, used, nb / db * 1000, nf / df * 1000, nb / kb, kf / kb
SALES = [  # （名前, 始まり, 終わり）＝日本時間の日付。楽天は 4日 20時〜11日 01:59 → 4日〜10日
    ('楽天スーパーSALE 3月', '2026-03-04', '2026-03-10'),
    ('楽天スーパーSALE 6月', '2026-06-04', '2026-06-10'),
    ('Amazon プライムデー（先行 7/7〜・本 7/10〜13）', '2026-07-07', '2026-07-13'),
    ('楽天スーパーSALE 9月', '2026-09-04', '2026-09-10'),
    ('Amazon プライム感謝祭（先行 10/13〜・本 10/16〜19）', '2026-10-13', '2026-10-19'),
    ('Amazon ブラックフライデー（先行 11/27〜29・本 11/30〜。11/30 まで）', '2026-11-27', '2026-11-30'),
]
sale_days = set()
for _, a, b in SALES:
    k = 0
    while day(a, k) <= b: sale_days.add(day(a, k)); k += 1
out = []
def P(x=''): print(x); out.append(x)
# 月ごとの広告費（どれくらいの規模で配信していたか）
mon = defaultdict(lambda: [0.0, 0.0])
for (c, d), v in C.items(): mon[d[:7]][0] += v[0]; mon[d[:7]][1] += v[1]
P('■ ① 月ごとの広告費と CPM（アカウント全体・商品の入れ替わりを含む）')
for m in sorted(mon):
    nd = len({d for (c, d) in C if d[:7] == m})
    P(f"  {m}: 広告費 {mon[m][0]/nd:,.0f}/日・CPM {mon[m][0]/mon[m][1]*1000:,.0f}")
P()
P('■ ② セールの期間 ↔ 直前の7日（同じキャンペーンどうし・セールの期間の表示の割合でそろえた）')
res = []
for name, a, b in SALES:
    win = []; k = 0
    while day(a, k) <= b: win.append(day(a, k)); k += 1
    pre = [day(a, -7 + i) for i in range(7)]
    r = compare(win, pre)
    acc_w = agg(win); acc_p = agg(pre)
    P(f"  {name}: {a[5:]}〜{b[5:]}（{len(win)}日）↔ {pre[0][5:]}〜{pre[-1][5:]}")
    if r:
        P(f"    CPM {r[4]:,.0f} → {r[3]:,.0f}（{r[0]:.2f}倍）・クリック1回 {r[6]:.0f} → {r[5]:.0f}円（{r[1]:.2f}倍）・比べたキャンペーン {r[2]}本｜アカウントの広告費 {acc_p[0]/7:,.0f} → {acc_w[0]/len(win):,.0f}/日")
        res.append((name, len(win), r[0], r[1]))
    else:
        P('    比べられるキャンペーンなし')
P()
# ふだんの揺れ: セールの日を含まない 4日・7日の窓（直前7日もセールを含まない）
def dist(L):
    out_ = []
    alld = sorted({d for (_, d) in C})
    for a in alld:
        win = [day(a, i) for i in range(L)]; pre = [day(a, -7 + i) for i in range(7)]
        if win[-1] > '2026-11-26' or pre[0] < '2026-02-01': continue
        if any(x in sale_days for x in win + pre): continue
        r = compare(win, pre)
        if r: out_.append(r[0])
    return out_
P('■ ③ ふだんの揺れ（セールを含まない窓 ↔ その直前の7日・同じやり方）')
for L in (4, 7):
    xs = dist(L); xs.sort()
    q = lambda p: xs[int(p * (len(xs) - 1))]
    P(f"  {L}日の窓 {len(xs)}個: CPM の倍率 中央値 {st.median(xs):.2f}・10%点 {q(0.10):.2f}・90%点 {q(0.90):.2f}・最大 {xs[-1]:.2f}")
    for name, Lw, cr, _ in res:
        if Lw == L:
            above = sum(1 for x in xs if x >= cr) / len(xs)
            P(f"    {name}: {cr:.2f}倍 → ふだんの窓で これ以上は {above*100:.0f}%")
P()
# 売上÷広告費（6/29〜）
sales = defaultdict(float); ad = defaultdict(float)
B = '/home/user/LOOana/data/daily/'
for r in csv.DictReader(open(B + 'daily_sales.csv', encoding='utf-8')): sales[r['date']] += float(r['gross']) - float(r['disc'])
for r in csv.DictReader(open(B + 'daily_ad.csv', encoding='utf-8')): ad[r['date']] += float(r['cost'])
P('■ ④ 売上÷広告費（Shopify 商品別売上の合計 ÷ Meta 広告費・6/29 以降のセールだけ）')
for name, a, b in SALES:
    if a < '2026-07-06': continue
    win = []; k = 0
    while day(a, k) <= b: win.append(day(a, k)); k += 1
    pre = [day(a, -7 + i) for i in range(7)]
    rw = sum(sales[d] for d in win) / sum(ad[d] for d in win); rp = sum(sales[d] for d in pre) / sum(ad[d] for d in pre)
    P(f"  {name}: 直前7日 {rp:.2f} → セール {rw:.2f}（{rw/rp:.2f}倍）")
open(W + 'sale_cpm_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
